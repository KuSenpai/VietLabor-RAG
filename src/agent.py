"""Agent (V6e): vòng lặp tool-calling tự viết trên retriever V5.

  câu hỏi -> [viết lại nếu không dấu / thành câu độc lập nếu có lịch sử] -> search_law(câu hỏi)
          -> điểm rerank top-1 < REFUSE_BELOW: từ chối bằng code, không gọi LLM
          -> vòng lặp: LLM gọi tool (search_law, get_article, check_validity, calculate) tối đa MAX_STEPS lượt
          -> kiểm tra trích dẫn bằng code; sai -> yêu cầu sửa 1 lần -> vẫn sai thì gỡ trích dẫn đó.

Gemini trả 429/503 hết lượt thử -> chuyển sang llm.FALLBACK (Groq) cho phần còn lại của câu hỏi.
Chạy thử: python src/agent.py "Làm 11 năm thì được nghỉ phép năm bao nhiêu ngày?"   (trace ghi vào logs/trace.jsonl)
"""
import ast
import functools
import json
import operator
import os
import re
import sys
import time

import llm
from numeric import calculation_issue, calculation_unit
import rag

MAX_STEPS = 6
# Số ứng viên đưa vào reranker. Trên CPU 2 luồng (HF Space CPU Basic) rerank top-20 mất ~37 s/lượt tìm
# (reports/week5.md) -> app.py đặt 0 (tắt rerank, chỉ hybrid RRF) khi máy không có GPU.
RERANK_N = int(os.environ.get("RERANK_N", 20))
# Chỉ dùng khi hard_refuse=True (V6). Điểm rerank (logit) top-1 của lượt tìm đầu, chọn trên dev: 18 câu có
# đáp án thấp nhất -2,81; 2 câu không có căn cứ -8,89 và -11,43 -> lấy khoảng giữa. Trên test ngưỡng này chặn nhầm
# 5 câu có đáp án và không ngưỡng nào tách được hai nhóm (reports/week4.md) -> mặc định tắt.
REFUSE_BELOW = -6.0
NUDGE = ("Trước khi kết luận không có căn cứ, hãy gọi search_law ít nhất một lần nữa với truy vấn khác: "
         "viết lại bằng thuật ngữ pháp lý, hoặc tách câu hỏi thành từng ý.")
K_TURNS = 3  # memory: số lượt giữ nguyên văn

SYSTEM = rag.SYSTEM + """
Bạn có công cụ: search_law, get_article, check_validity, calculate. Kết quả tìm kiếm ban đầu cho câu hỏi đã có sẵn.
- Câu hỏi nhiều ý, hoặc trích đoạn chưa đủ: viết 1 dòng kế hoạch rồi gọi search_law với truy vấn con, dùng thuật ngữ pháp lý thay cho cách nói thường (ví dụ "thỏa thuận miệng" -> "giao kết hợp đồng lao động bằng lời nói", "trừ lương" -> "phạt tiền, cắt lương thay việc xử lý kỷ luật").
- Cần một con số ở văn bản khác (ví dụ lương tối thiểu vùng) thì tìm tiếp, không tự giả định.
- Trích đoạn dẫn chiếu "khoản Y Điều X" hoặc chỉ là một phần của Điều: gọi get_article.
- Mọi phép tính, kể cả đơn giản, phải gọi calculate; không tự nhẩm.
- Chỉ trích dẫn trích đoạn đã nhận được từ công cụ."""

STANDALONE = """Dựa vào hội thoại trước, viết lại câu hỏi cuối thành một câu hỏi độc lập, tiếng Việt có dấu, đủ ngữ cảnh để tra luật.
Chỉ trả về câu hỏi.
Hội thoại trước:
{history}
Câu hỏi cuối: {q}"""

SUMMARY = """Tóm tắt ngắn (tối đa 3 câu) những dữ kiện người dùng đã nêu và kết luận đã đưa ra, để dùng cho các câu hỏi sau.
Tóm tắt cũ: {old}
Hỏi: {q}
Đáp: {a}"""


def _fn(name, desc, props, required):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": props, "required": required}}}


TOOLS = [
    _fn("search_law", "Tìm trích đoạn luật lao động liên quan (hybrid + rerank). Gọi nhiều lần với truy vấn con khi câu hỏi có nhiều ý.",
        {"query": {"type": "string", "description": "Truy vấn tiếng Việt có dấu, dùng thuật ngữ pháp lý"}}, ["query"]),
    _fn("get_article", "Lấy nguyên văn cả một Điều (mọi khoản), ví dụ khi trích đoạn dẫn chiếu Điều khác.",
        {"doc_id": {"type": "string", "description": "Mã văn bản trong nhãn trích đoạn, ví dụ 139264"},
         "dieu": {"type": "integer"}}, ["doc_id", "dieu"]),
    _fn("check_validity", "Tình trạng hiệu lực và các văn bản sửa đổi/thay thế của một văn bản.",
        {"doc_id": {"type": "string"}}, ["doc_id"]),
    _fn("calculate", "Tính biểu thức số học: số, + - * /, ngoặc. Dấu thập phân là dấu chấm, không dùng dấu phân cách nghìn.",
        {"expression": {"type": "string", "description": "Ví dụ 40000 * 1.5 * 10"},
         "explanation": {"type": "string", "description": "Diễn giải phép tính theo điều luật"}}, ["expression"]),
]

# ---------- tool ----------

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg, ast.UAdd: operator.pos}


def calculate(expression: str, explanation: str = "", *, require_operation: bool = False) -> dict:
    """Đi cây AST, chỉ cho số và + - * / (không eval: chuỗi do LLM sinh)."""
    def ev(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("chỉ cho phép số, + - * /, ngoặc; thập phân dùng dấu chấm, không dùng dấu phân cách nghìn")
    node = ast.parse(expression.replace("×", "*").replace("÷", "/"), mode="eval").body
    if require_operation and not any(isinstance(n, ast.BinOp) for n in ast.walk(node)):
        raise ValueError("Cần biểu thức tính, không chỉ một hằng số.")
    x = ev(node)
    x = round(x, 6)
    x = int(x) if x == int(x) else x
    return {"result": x, "formatted": f"{x:,}".replace(",", "_").replace(".", ",").replace("_", ".")}


@functools.cache
def _articles() -> dict:
    out = {}
    for c in rag._index()[0]:
        out.setdefault((c["doc_id"], c["dieu"]), []).append(c)
    return out


def get_article(doc_id: str, dieu: int) -> tuple[list[dict], str] | None:
    """Ghép các chunk của 1 Điều: bỏ dòng breadcrumb đầu mỗi chunk, và dòng mở đầu khoản mà chunk điểm lặp lại.

    Chỉ bỏ dòng đầu trùng với dòng đầu của chunk liền trước. Không bỏ mọi dòng trùng: "a) Phạt cảnh cáo;"
    lặp hợp lệ ở nhiều khoản (Điều 58 NĐ 283), bỏ đi thì khoản 8 mất luôn mức phạt.
    """
    cs = _articles().get((str(doc_id), int(dieu)))
    if not cs:
        return None
    lines, prev = [], None
    for c in cs:
        body = c["text"].split("\n")[1:]
        lines += body[1:] if body and body[0] == prev else body
        prev = body[0] if body else None
    return cs, f"{rag.label(cs[0])} – Điều {dieu}. {cs[0]['dieu_title']}\n" + "\n".join(lines)


_STATUS = {"Còn hiệu lực": "con_hieu_luc", "Hết hiệu lực toàn bộ": "het_hieu_luc",
           "Hết hiệu lực một phần": "het_hieu_luc_mot_phan"}
_REL = {"Sửa đổi, bổ sung", "Văn bản được sửa đổi", "Thay thế", "Bãi bỏ", "Hợp nhất",
        "Văn bản quy định hết hiệu lực 1 phần", "Văn bản bị hết hiệu lực 1 phần"}


def check_validity(doc_id: str) -> dict:
    m = _metadata().get(str(doc_id))
    if not m:
        return {"error": f"không có văn bản {doc_id} trong corpus"}
    return {"so_ky_hieu": m["so_ky_hieu"], "status": _STATUS.get(m["tinh_trang_hieu_luc"], m["tinh_trang_hieu_luc"]),
            "effective_date": m.get("ngay_co_hieu_luc"), "end_date": m.get("ngay_het_hieu_luc"),
            "note": m.get("status_note"),
            # chiều quan hệ giữ như nguồn dữ liệu, chưa kiểm chứng (xem ingest.build_metadata)
            "related": sorted({f"{r['relationship']}: {r['other_so_ky_hieu']}" for r in m["relations"]
                               if r["relationship"] in _REL and r["other_so_ky_hieu"]})}


@functools.cache
def _metadata() -> dict:
    return json.loads((rag.R.CACHE.parent / "metadata.json").read_text(encoding="utf-8"))


def _fmt(hits: list[dict], seen: dict) -> str:
    out = []
    for c in hits:
        head = f"{rag.label(c)} – Điều {c['dieu']}. {c['dieu_title']} | điểm {c['score']:.1f}"
        out.append(head + ("\n(đã có ở trên)" if c["chunk_id"] in seen else "\n" + c["text"]))
        seen[c["chunk_id"]] = c
    return "\n\n".join(out)


def run_tool(name: str, args: dict, seen: dict, rerank_n: int = RERANK_N) -> str:
    if name == "search_law":
        return _fmt(rag.search(args["query"], k=5, rerank_n=rerank_n), seen)
    if name == "get_article":
        r = get_article(args["doc_id"], args["dieu"])
        if not r:
            return "not_found"
        seen.update((c["chunk_id"], c) for c in r[0])
        return r[1]
    if name == "check_validity":
        return json.dumps(check_validity(args["doc_id"]), ensure_ascii=False)
    if name == "calculate":
        return json.dumps(calculate(args["expression"]), ensure_ascii=False)
    return f"không có công cụ {name}"


# ---------- vòng lặp ----------

def _for_provider(provider: str, msgs: list[dict]) -> list[dict]:
    """Groq không nhận trường riêng của Gemini (thought_signature) và reasoning của chính nó."""
    if provider == "gemini":
        return msgs
    out = []
    for m in msgs:
        m = {k: v for k, v in m.items() if k not in ("reasoning", "extra_content")}
        if m.get("tool_calls"):
            m["tool_calls"] = [{k: v for k, v in tc.items() if k != "extra_content"} for tc in m["tool_calls"]]
        out.append(m)
    return out


def _drop_invalid(text: str, invalid: list[str]) -> str:
    bad = set(invalid)

    def fix(m):
        keep = [x.strip() for x in re.split(r"[,;]", m[1]) if x.strip() and x.strip() not in bad]
        return f"[{', '.join(keep)}]" if keep else ""
    return rag.CITE.sub(fix, text)


def answer(question: str, history: list[dict] | None = None, trace_path=None, hard_refuse: bool = False,
           rerank_n: int | None = None, calculation_guard: bool = True) -> dict:
    """hard_refuse=True: cấu hình V6 (từ chối bằng code khi điểm thấp). False (V6b): điểm thấp không chặn;
    model muốn từ chối mà chưa tìm thêm lần nào thì bị yêu cầu tìm lại 1 lần."""
    rerank_n = RERANK_N if rerank_n is None else rerank_n
    t0 = time.perf_counter()
    trace, usage, seen, warnings = [], [], {}, []
    provider = [llm.GEN]

    def log(kind, name, inp, out, t, tokens=0):
        trace.append({"step": len(trace), "kind": kind, "name": name, "input": inp, "output": str(out)[:300],
                      "tokens": tokens, "seconds": round(t, 2)})

    def call(msgs, **kw):
        while True:
            p, m = provider[0]
            try:
                r = llm.chat(_for_provider(p, msgs), p, m, retries=3 if p == "gemini" else 5, **kw)
            except llm.RateLimited:
                if provider[0] == llm.FALLBACK:
                    raise
                provider[0] = llm.FALLBACK
                log("event", "fallback", p, llm.FALLBACK[1], 0)
                continue
            usage.append(r["usage"])
            calls = [f"{tc['function']['name']}({tc['function']['arguments']})" for tc in r["message"].get("tool_calls") or []]
            log("llm", m, f"{len(msgs)} messages", r["text"] or "; ".join(calls), r["seconds"],
                r["usage"].get("total_tokens", 0))
            return r

    def simple(prompt):  # gọi 1 lượt không tool, có fallback
        return call([{"role": "user", "content": prompt}])["text"]

    query = question
    if history:
        convo = "\n".join(f"{m['role']}: {m['content']}" for m in history)
        query = simple(STANDALONE.format(history=convo, q=question))
    elif rag.needs_rewrite(question):
        query = simple(rag.REWRITE.format(q=question))

    unit = calculation_unit(query) if calculation_guard else None
    calculated = []
    nudged = False
    t1 = time.perf_counter()
    hits = rag.search(query, k=5, rerank_n=rerank_n)
    log("tool", "search_law", query, [h["chunk_id"] for h in hits], time.perf_counter() - t1)
    if hard_refuse and hits[0]["score"] < REFUSE_BELOW:
        text = f"{rag.REFUSAL} trong các văn bản được cung cấp."
        log("guard", "refuse_low_score", f"{hits[0]['score']:.2f} < {REFUSE_BELOW}", text, 0)
    else:
        msgs = [{"role": "system", "content": SYSTEM}, *(history or []),
                {"role": "user", "content": f"Kết quả search_law(\"{query}\"):\n\n{_fmt(hits, seen)}\n\nCâu hỏi: {question}"}]
        if unit:
            msgs[0]["content"] += (f"\nNếu đủ căn cứ, gọi calculate lần cuối cho đáp số chính theo đơn vị {unit}. "
                                   f"Kết thúc bằng dòng 'Đáp số: <số> {unit}' kèm trích dẫn. "
                                   "Không truyền hằng số thay phép tính.")
            if unit == "%":
                msgs[0]["content"] += (
                    "\nDùng điểm phần trăm. Nếu một khoản là a% của mức b%, bắt buộc nhập "
                    "a/100*b vào biểu thức calculate, không cộng trực tiếp a. "
                    "Viết phép tính phần trăm đầy đủ trong lời giải, khớp với biểu thức đã gọi.")
        for step in range(MAX_STEPS):
            r = call(msgs, tools=TOOLS, tool_choice="none" if step == MAX_STEPS - 1 else None)
            msgs.append(r["message"])
            tool_calls = r["message"].get("tool_calls") or []
            if step == MAX_STEPS - 1:
                break
            if not tool_calls:
                searched = sum(s["name"] == "search_law" for s in trace)
                if (not hard_refuse and searched < 2 and rag.REFUSAL.lower() in r["text"].lower()
                        and not any(s["name"] == "nudge_research" for s in trace)):
                    msgs.append({"role": "user", "content": NUDGE})
                    log("guard", "nudge_research", f"điểm top-1 {hits[0]['score']:.2f}", NUDGE, 0)
                    continue
                issue = calculation_issue(r["text"], unit, calculated)
                if (issue and not nudged and step + 2 < MAX_STEPS
                        and rag.REFUSAL.lower() not in r["text"].lower()):
                    nudged = True
                    log("guard", "calculation_retry", issue, unit, 0)
                    msgs.append({"role": "user", "content": (
                        f"{issue}. Nếu đủ dữ kiện, gọi calculate để tính tổng cuối cùng theo {unit}, "
                        "dùng đúng cơ sở cho từng thành phần. Sau đó viết lại kèm căn cứ và "
                        f"kết thúc bằng 'Đáp số: <số> {unit}'. Không tự đặt dữ kiện.")})
                    continue
                break
            for tc in tool_calls:
                t1, name = time.perf_counter(), tc["function"]["name"]
                try:
                    args = json.loads(tc["function"]["arguments"] or "{}")
                    if name == "calculate" and unit:
                        result = calculate(args["expression"], require_operation=True)
                        calculated.append(result["result"])
                        out = json.dumps(result, ensure_ascii=False)
                    else:
                        out = run_tool(name, args, seen, rerank_n)
                except Exception as e:  # tham số sai, biểu thức lỗi...: trả lỗi để model tự sửa
                    args, out = tc["function"]["arguments"], f"Lỗi: {e}"
                log("tool", name, args, out, time.perf_counter() - t1)
                msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": out})
        text = r["text"] or f"{rag.REFUSAL} trong các văn bản được cung cấp."

        cit = rag.check_citations(text, list(seen.values()))
        if cit["invalid"] and not cit["refused"]:
            msgs.append({"role": "user", "content": f"Các trích dẫn sau không có trong trích đoạn đã tra: {', '.join(cit['invalid'])}. "
                         "Viết lại toàn bộ câu trả lời, chỉ trích dẫn trích đoạn đã nhận; ý nào không có căn cứ thì bỏ."})
            text = call(msgs, tools=TOOLS, tool_choice="none")["text"] or text
            cit = rag.check_citations(text, list(seen.values()))
            if cit["invalid"]:
                warnings.append(f"Đã gỡ trích dẫn không kiểm chứng được: {', '.join(cit['invalid'])}")
                text = _drop_invalid(text, cit["invalid"])

    cit = rag.check_citations(text, list(seen.values()))
    if unit and not cit["refused"]:
        issue = calculation_issue(text, unit, calculated)
        if issue:
            log("guard", "calculation_unverified", issue, unit, 0)
            warnings.append(f"{issue}. Chưa xác minh được kết quả tính toán.")
            text = f"{rag.REFUSAL} để xác nhận đáp số. Vui lòng kiểm tra lại dữ kiện và công thức."
            cit = rag.check_citations(text, list(seen.values()))
    expired = rag._expired()
    for doc in dict.fromkeys(v.split(":")[0] for v in cit["valid"]):
        if doc in expired:
            warnings.append(f"Có trích dẫn văn bản {_metadata()[doc]['so_ky_hieu']}, đã hết hiệu lực từ {expired[doc]}.")
    out = {"question": question, "query": query, "answer": text, "chunks": list(seen), "citations": cit,
           "warnings": warnings, "provider": provider[0][1],
           "seconds": {"total": time.perf_counter() - t0,
                       "llm": sum(s["seconds"] for s in trace if s["kind"] == "llm"),
                       "tools": sum(s["seconds"] for s in trace if s["kind"] == "tool")},
           "tokens": sum(u.get("total_tokens", 0) for u in usage), "llm_calls": len(usage),
           "tool_calls": sum(s["kind"] == "tool" for s in trace), "trace": trace}
    if trace_path:
        with open(trace_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(out, ensure_ascii=False) + "\n")
    return out


class Session:
    """Short-term memory: K lượt gần nhất giữ nguyên văn, lượt cũ hơn gộp thành 1 đoạn tóm tắt."""

    def __init__(self, k: int = K_TURNS):
        self.k, self.turns, self.summary = k, [], ""

    def history(self) -> list[dict]:
        h = [{"role": "user", "content": f"Tóm tắt hội thoại trước: {self.summary}"},
             {"role": "assistant", "content": "Đã ghi nhận."}] if self.summary else []
        for q, a in self.turns:
            h += [{"role": "user", "content": q}, {"role": "assistant", "content": a}]
        return h

    def ask(self, question: str, **kw) -> dict:
        r = answer(question, history=self.history(), **kw)
        self.turns.append((question, r["answer"]))
        while len(self.turns) > self.k:
            q, a = self.turns[0]
            prompt = SUMMARY.format(old=self.summary or "(chưa có)", q=q, a=a)
            try:
                summary = llm.chat([{"role": "user", "content": prompt}])["text"].strip()
            except (RuntimeError, OSError, ValueError, KeyError, IndexError):
                summary = ""
            if summary:
                self.summary = summary
                self.turns.pop(0)
            else:
                r["warnings"].append("Chưa tóm tắt được lịch sử. Đã giữ nguyên các lượt trò chuyện.")
                return r
        return r


if __name__ == "__main__":
    (logs := rag.R.CACHE.parent.parent / "logs").mkdir(exist_ok=True)
    r = answer(" ".join(sys.argv[1:]) or "Làm 11 năm thì được nghỉ phép năm bao nhiêu ngày?", trace_path=logs / "trace.jsonl")
    for s in r["trace"]:
        print(f"{s['step']:>2} {s['kind']:5} {s['name']:20} {str(s['input'])[:80]:80} -> {s['output'][:100]}")
    print("\n" + r["answer"], *r["warnings"], sep="\n")
