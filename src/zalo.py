"""Benchmark Zalo AI Legal Text Retrieval 2021 (bản đóng gói MTEB của GreenNode trên HF).

Chỉ dùng để đo retrieval (tuần 2), không đưa vào corpus của app: văn bản đã cũ (2021).
Chạy:  python src/zalo.py   -> tải (cache HF) và in thống kê kiểm tra định dạng.
"""
import json
from collections import defaultdict

HF_REPO = "GreenNode/zalo-ai-legal-text-retrieval-vn"
HF_REV = "12d76d4d04b94ceada970fcfbe7fec20bfa97389"  # bản ngày 2026-01-08


def _jsonl(name: str) -> list[dict]:
    from huggingface_hub import hf_hub_download
    path = hf_hub_download(HF_REPO, name, repo_type="dataset", revision=HF_REV)
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def load(split: str = "test") -> tuple[dict, dict, dict]:
    """-> (corpus {id: {title, text}}, queries {id: text}, qrels {query_id: {corpus_id: score}})."""
    corpus = {d["_id"]: {"title": d.get("title", ""), "text": d["text"]} for d in _jsonl("corpus.jsonl")}
    queries = {q["_id"]: q["text"] for q in _jsonl("queries.jsonl")}
    qrels = defaultdict(dict)
    for r in _jsonl(f"qrels/{split}.jsonl"):
        qrels[r["query-id"]][r["corpus-id"]] = r["score"]
    return corpus, {q: queries[q] for q in qrels}, dict(qrels)


if __name__ == "__main__":
    import statistics
    corpus, queries, qrels = load("test")
    _, tr_q, tr_qrels = load("train")
    missing_docs = {c for rel in qrels.values() for c in rel if c not in corpus}
    print(f"corpus: {len(corpus)} | test queries: {len(queries)} | train queries: {len(tr_q)}")
    print(f"test qrels: {sum(map(len, qrels.values()))} cặp, TB {statistics.mean(map(len, qrels.values())):.2f} điều đúng/câu")
    print(f"qrels trỏ tới doc không có trong corpus: {len(missing_docs)}")
    print(f"trùng query giữa train và test: {len(set(queries.values()) & set(tr_q.values()))}")
    print("độ dài doc (âm tiết) median:", statistics.median(len(d["text"].split()) for d in corpus.values()))
    q, rel = next(iter(qrels.items()))
    print("\nVí dụ:", queries[q], "->", rel)
    for c in rel:
        print("  ", c, corpus[c]["title"][:80], "|", corpus[c]["text"][:200])
