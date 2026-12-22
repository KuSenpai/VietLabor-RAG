"""Naive RAG (V4/V5) trên corpus luật lao động.

  câu hỏi -> [viết lại nếu gần như không dấu] -> hybrid RRF (BM25 bigram + Vietnamese_Embedding)
          -> [rerank top-20] -> top-k chunk -> LLM trả lời có trích dẫn [doc_id:dieu] / [doc_id:dieu:khoan]
          -> kiểm tra trích dẫn bằng code (không cần LLM).

Chạy thử: python src/rag.py "Thử việc tối đa bao nhiêu ngày?"
"""
import functools
import hashlib
import json
import re
import shutil
import sys
import time

import numpy as np

import llm
import retrieval as R

REFUSAL = "Không tìm thấy căn cứ"
CITE = re.compile(r"\[(\d[\d-]*:[^\]]*)\]")  # mọi thứ trông như trích dẫn: [số:...]; mã ngoài dataset dạng 283-2026
CITE_OK = re.compile(r"(\d[\d-]*):(\d+)(?::(\d+)(?:[–-](\d+))?(?::([a-zđ])(?::?([a-zđ]?\d+))?)?)?")  # doc:điều[:khoản[–khoản][:điểm]]

SYSTEM = f"""Bạn là trợ lý tra cứu pháp luật lao động Việt Nam. Chỉ trả lời dựa trên các trích đoạn văn bản được cung cấp.
Quy tắc:
- Mỗi ý phải kèm trích dẫn đúng định dạng [mã_văn_bản:điều] hoặc [mã_văn_bản:điều:khoản] hoặc [mã_văn_bản:điều:khoản:điểm], lấy từ nhãn của trích đoạn. Ví dụ: [139264:25], [139264:35:2], [152668:8:3:c]. Thông tin lấy từ câu hỏi thì không cần trích dẫn.
- Trích đoạn có ghi "HẾT HIỆU LỰC" chỉ dùng cho hành vi/sự việc xảy ra trước ngày đó; nếu có văn bản còn hiệu lực về cùng vấn đề thì trả lời theo văn bản còn hiệu lực.
- Ghi chú trong ngoặc ở nhãn trích đoạn là thông tin cập nhật về hiệu lực, mức phạt, cơ quan có thẩm quyền: phải áp dụng khi trả lời, ưu tiên hơn chữ trong trích đoạn.
- Nhãn trích đoạn ghi mức phạt là "mức cho cá nhân" thì khi người vi phạm là công ty, doanh nghiệp, tổ chức phải nêu mức cho tổ chức (gấp 02 lần) và nói rõ cách tính.
- Không dùng kiến thức ngoài trích đoạn. Không bịa số liệu, điều, khoản.
- Nếu trích đoạn không đủ để trả lời, chỉ trả lời: "{REFUSAL} trong các văn bản được cung cấp."
- Câu hỏi có phép tính thì trình bày từng bước tính.
- Trả lời ngắn gọn bằng tiếng Việt, rõ ràng cho người không học luật. Không dùng LaTeX; viết phép tính bằng chữ số thường (ví dụ 4,5 x 6.000.000 = 27.000.000 đồng)."""

REWRITE = """Viết lại câu hỏi pháp luật lao động sau thành tiếng Việt có dấu đầy đủ, bung các từ viết tắt (ví dụ NLĐ -> người lao động, cty -> công ty, ko -> không).
Giữ nguyên ý, không thêm thông tin. Chỉ trả về câu hỏi đã viết lại.
Câu hỏi: {q}"""


@functools.cache
def _index():
    """Nạp 1 lần: chunk, BM25 bigram, embedding chunk (dùng chung cache với eval_retrieval)."""
    import pickle
    chunks = [json.loads(x) for x in (R.CACHE.parent / "chunks.jsonl").open(encoding="utf-8")]
    R.CACHE.mkdir(parents=True, exist_ok=True)
    tok_path, sha_path = R.CACHE / "tok_dev_bigram.pkl", R.CACHE / "corpus.sha1"
    sha = hashlib.sha1("\n".join(c["text"] for c in chunks).encode()).hexdigest()
    if not sha_path.exists() or sha_path.read_text() != sha:
        # Nội dung chunk đổi mà số lượng giữ nguyên thì cache theo độ dài không phát hiện được -> xoá cả hai cache.
        tok_path.unlink(missing_ok=True)
        (R.CACHE / "emb_dev_vn-emb.npy").unlink(missing_ok=True)
        shutil.rmtree(R.CACHE / "emb_dev_vn-emb.parts", ignore_errors=True)
    docs = pickle.loads(tok_path.read_bytes()) if tok_path.exists() else []
    if len(docs) != len(chunks):
        docs = [R.syllable_bigrams(c["text"]) for c in chunks]
        tok_path.write_bytes(pickle.dumps(docs))
    emb = R.encode("vn-emb", [c["text"] for c in chunks], cache_name="emb_dev_vn-emb").astype(np.float32)
    sha_path.write_text(sha)
    return chunks, R.BM25(docs), emb


def needs_rewrite(q: str) -> bool:
    """Câu gõ không dấu: < 30% âm tiết có ký tự ngoài ASCII (câu có dấu bình thường ~60–80%)."""
    words = re.findall(r"\w+", q)
    return bool(words) and sum(not w.isascii() for w in words) / len(words) < 0.3


def search(query: str, k: int = 5, rerank_n: int = 20, depth: int = 100) -> list[dict]:
    chunks, bm25, emb = _index()
    qv = R.encode("vn-emb", [query], device="cpu")[0].astype(np.float32)  # GPU để dành cho reranker
    s = R.rrf([R.top_k(bm25.scores(R.syllable_bigrams(query)), depth), R.top_k(emb @ qv, depth)], len(chunks))
    idx = R.top_k(s, max(k, rerank_n))
    if rerank_n:
        ce = R.rerank(query, [chunks[i]["text"] for i in idx])
        order = np.argsort(-ce)
        idx, scores = idx[order], ce[order]
    else:
        scores = s[idx]
    return [{**chunks[i], "score": float(sc)} for i, sc in zip(idx[:k], scores[:k])]


@functools.cache
def _expired() -> dict:
    """doc_id -> ngày hết hiệu lực, chỉ văn bản hết hiệu lực toàn bộ (hết một phần thì quá nhiều, không gắn)."""
    meta = json.loads((R.CACHE.parent / "metadata.json").read_text(encoding="utf-8"))
    return {i: m["ngay_het_hieu_luc"] for i, m in meta.items() if m["tinh_trang_hieu_luc"] == "Hết hiệu lực toàn bộ"}


# Khoản 1 Điều 7 NĐ 283/2026: mức phạt tiền ở Chương II–IV (Điều 8–53) là mức cho cá nhân, tổ chức gấp 02 lần;
# trừ các khoản dưới đây là mức cho tổ chức (None = cả Điều). Chép tay từ Điều 7; LLM hay bỏ sót quy tắc
# này vì nó nằm ở Điều khác với khung phạt (t11, h09, d11 trong reports/week6.md).
ORG_LEVEL = {8: None, 9: None, 10: {3}, 19: {3, 4, 5, 6}, 36: {2, 4}, 37: {1}, 38: {1, 5, 6, 7, 8}, 42: {3},
             48: {6, 11}, 49: None, 50: set(range(1, 9)), 52: set(range(1, 7)), 53: {4}}


def fine_note(doc_id: str, dieu: int) -> str:
    if doc_id != "283-2026" or not 8 <= dieu <= 53:
        return ""
    org = ORG_LEVEL.get(dieu, set())
    if org is None:
        return "mức phạt tiền ở Điều này là mức cho tổ chức; cá nhân bằng 1/2 (Điều 7)"
    rule = "mức phạt tiền ở Điều này là mức cho cá nhân; tổ chức (công ty, doanh nghiệp) bị phạt gấp 02 lần (Điều 7)"
    return rule + (f"; riêng khoản {', '.join(map(str, sorted(org)))} là mức cho tổ chức" if org else "")


# Chính quyền cấp huyện bãi bỏ từ 01/07/2025 nhưng corpus (bản gốc 2019–2022) vẫn ghi "cấp huyện" (t04).
# Chỉ Điều 211 đã tra được cơ quan thay thế, qua báo chí, chưa đối chiếu nguyên văn NĐ 129/2025 [cần kiểm tra].
DISTRICT = {("139264", 211): "từ 01/07/2025 đến hết 28/02/2027, Chủ tịch Ủy ban nhân dân cấp xã nơi doanh nghiệp "
                             "đặt trụ sở chính chủ trì thay cấp huyện (Điều 70 Nghị định 129/2025/NĐ-CP)"}


@functools.cache
def _district() -> set:
    lines = (R.CACHE.parent / "chunks.jsonl").open(encoding="utf-8")
    return {(c["doc_id"], c["dieu"]) for c in map(json.loads, lines) if "cấp huyện" in c["text"]}


def district_note(doc_id: str, dieu: int) -> str:
    if (doc_id, dieu) not in _district():
        return ""
    return "chính quyền cấp huyện đã bãi bỏ từ 01/07/2025; " + DISTRICT.get(
        (doc_id, dieu), "nhiệm vụ của cấp huyện ở Điều này nay do cơ quan khác thực hiện")


def label(c: dict) -> str:
    end = _expired().get(c["doc_id"])
    notes = [f"HẾT HIỆU LỰC từ {end}"] * bool(end) + [n for n in (fine_note(c["doc_id"], c["dieu"]),
                                                                   district_note(c["doc_id"], c["dieu"])) if n]
    return f"[{c['doc_id']}:{c['dieu']}] {c['so_ky_hieu']}" + "".join(f" ({n})" for n in notes)


def check_citations(text: str, chunks: list[dict]) -> dict:
    """Chỉ chấp nhận Điều, khoản và nhãn điểm có trong đoạn đã cung cấp."""
    articles = {}
    for c in chunks:
        clauses = articles.setdefault((c["doc_id"], c["dieu"]), {})
        for k in c["khoan"]:
            clauses.setdefault(k, set())
        current = None
        for line in c.get("text", "").splitlines():
            if m := re.match(r"^(\d+)\.\s", line):
                current = int(m[1])
            elif current in c["khoan"] and (m := re.match(r"^([a-zđ]\d*)\)\s", line)):
                clauses[current].add(m[1])

    def supported(m):
        clauses = articles.get((m[1], int(m[2])))
        if clauses is None or not m[3]:
            return clauses is not None
        start, end = int(m[3]), int(m[4] or m[3])
        if end < start or end - start >= len(clauses):
            return False
        point, sub = m[5], m[6]
        if sub:
            point = point + sub if sub.isdigit() else sub
            if not point.startswith(m[5]):
                return False
        return all(k in clauses and (not point or point in clauses[k]) for k in range(start, end + 1))

    valid, invalid = [], []
    # LLM hay gộp nhiều mã trong 1 cặp ngoặc, ghi khoảng khoản "1–2", điểm con "d1": vẫn là trích dẫn thật.
    for group in CITE.findall(text):
        for cite in (x.strip() for x in re.split(r"[,;]", group) if x.strip()):
            m = CITE_OK.fullmatch(cite)
            ok = m and supported(m)
            (valid if ok else invalid).append(cite)
    return {"valid": valid, "invalid": invalid, "refused": REFUSAL.lower() in text.lower()}


def rewrite_query(question: str) -> dict | None:
    """Câu gõ không dấu -> LLM viết lại có dấu (kết quả llm.chat); câu bình thường -> None."""
    return llm.chat([{"role": "user", "content": REWRITE.format(q=question)}]) if needs_rewrite(question) else None


def answer(question: str, k: int = 5, rerank_n: int = 20, rewrite: bool = True) -> dict:
    t, usage = {}, []
    t0 = time.perf_counter()
    query = question
    if rewrite and (r := rewrite_query(question)):
        query, t["rewrite"] = r["text"], r["seconds"]
        usage.append(r["usage"])
    t1 = time.perf_counter()
    hits = search(query, k=k, rerank_n=rerank_n)
    t["retrieval"] = time.perf_counter() - t1
    context = "\n\n".join(f"{label(c)}\n{c['text']}" for c in hits)
    r = llm.chat([{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": f"Trích đoạn:\n\n{context}\n\nCâu hỏi: {question}"}])
    t["llm"], t["total"] = r["seconds"], time.perf_counter() - t0
    usage.append(r["usage"])
    return {"question": question, "query": query, "answer": r["text"], "chunks": [c["chunk_id"] for c in hits],
            "citations": check_citations(r["text"], hits), "seconds": t,
            "tokens": sum(u.get("total_tokens", 0) for u in usage), "llm_calls": len(usage)}


if __name__ == "__main__":
    out = answer(" ".join(sys.argv[1:]) or "Thử việc tối đa bao nhiêu ngày?")
    print(json.dumps(out, ensure_ascii=False, indent=1))
