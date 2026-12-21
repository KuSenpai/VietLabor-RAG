"""Đánh giá retrieval ở cấp Điều: Hit@1/5/10, MRR@10 (kèm 95% bootstrap CI), Recall@10, độ trễ.

Chạy:
  python src/eval_retrieval.py --dataset zalo
  python src/eval_retrieval.py --dataset dev --configs bm25_word,dense_vn-emb,dense_vn-emb_nobc

Dataset:
  zalo  Zalo Legal 2021 test (788 câu, 61.425 điều) — benchmark công khai.
  dev   eval/dev_set.jsonl (câu có đáp án) trên corpus luật lao động của app (data/chunks.jsonl).
Config: bm25_{syl|bigram|pyvi|word}[_abbr] (word = underthesea) | dense_{bge-m3|vn-emb}
        | hybrid = RRF(bm25_bigram, dense_vn-emb) | hybrid_rrN = hybrid + rerank top-N chunk.
        Hậu tố _nobc = bỏ breadcrumb (chỉ dev). Ép chạy CPU: đặt CUDA_VISIBLE_DEVICES=-1.
Kết quả từng câu lưu ở eval/results/retrieval_{dataset}.json để so sánh theo cặp.
"""
import argparse
import json
import pickle
import time
from pathlib import Path

import numpy as np

import retrieval as R

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "eval" / "results"
TOKENIZERS = {"syl": R.syllables, "bigram": R.syllable_bigrams, "word": R.words, "pyvi": R.words_pyvi}
DEFAULT = ["bm25_syl", "bm25_bigram", "bm25_pyvi", "bm25_pyvi_abbr", "bm25_word", "dense_bge-m3", "dense_vn-emb"]
DEPTH = 100  # số chunk lấy ra trước khi gộp theo Điều


def load_dataset(name: str):
    """-> keys[i] (Điều của tài liệu i), texts, texts_no_breadcrumb, queries [(id, text, relevant, gold)]."""
    if name == "zalo":
        import zalo
        corpus, queries, qrels = zalo.load("test")
        keys = list(corpus)
        texts = [f"{corpus[k]['title']}\n{corpus[k]['text']}" for k in keys]
        qs = [(q, queries[q], set(rel), set(rel)) for q, rel in qrels.items()]
        return keys, texts, texts, qs
    chunks = [json.loads(x) for x in (ROOT / "data" / "chunks.jsonl").open(encoding="utf-8")]
    keys = [f"{c['doc_id']}:{c['dieu']}" for c in chunks]
    texts = [c["text"] for c in chunks]
    nobc = [c["text"].split("\n", 1)[1] if "\n" in c["text"] else c["text"] for c in chunks]
    qs = []
    for line in (ROOT / "eval" / "dev_set.jsonl").open(encoding="utf-8"):
        q = json.loads(line)
        if q["answerable"]:
            gold = {f"{g['doc_id']}:{g['dieu']}" for g in q["gold"]}
            ok = gold | {f"{g['doc_id']}:{g['dieu']}" for g in q.get("acceptable", [])}
            qs.append((q["id"], q["question"], ok, gold))
    return keys, texts, nobc, qs


def make_searcher(cfg: str, dataset: str, texts: list[str], queries: list[str]):
    """-> hàm(query) -> mảng điểm trên toàn corpus (chỉ thứ tự là quan trọng)."""
    parts = cfg.split("_")
    kind, abbr = parts[0], "abbr" in parts
    if kind == "hybrid":
        nobc = "_nobc" if "nobc" in parts else ""
        subs = [make_searcher(c + nobc, dataset, texts, queries) for c in ("bm25_bigram", "dense_vn-emb")]
        fused = lambda q: R.rrf([R.top_k(f(q), DEPTH) for f in subs], len(texts))
        n = next((int(p[2:]) for p in parts if p.startswith("rr")), 0)
        if not n:
            return fused

        def reranked(q):
            s = fused(q)
            idx = R.top_k(s, n)
            order = idx[np.argsort(-R.rerank(q, [texts[i] for i in idx]))]
            s[order] = 100 + np.arange(n, 0, -1)  # top-n theo reranker, phần sau giữ thứ tự RRF
            return s
        return reranked
    if kind == "bm25":
        tok_name = parts[1]
        tok = TOKENIZERS[tok_name]
        nobc = "_nobc" if "nobc" in parts else ""
        path = R.CACHE / f"tok_{dataset}{nobc}_{tok_name}.pkl"
        docs = pickle.loads(path.read_bytes()) if path.exists() else []
        if len(docs) != len(texts):  # corpus đổi (vd. thêm văn bản) -> tách từ lại
            t0 = time.perf_counter()
            docs = [tok(t) for t in texts]
            print(f"  tách từ corpus ({tok_name}): {time.perf_counter() - t0:.0f}s")
            R.CACHE.mkdir(parents=True, exist_ok=True)
            path.write_bytes(pickle.dumps(docs))
        bm25 = R.BM25(docs)
        return lambda q: bm25.scores(tok(R.expand_abbreviations(q) if abbr else q))
    model = parts[1]
    nobc = "_nobc" if "nobc" in parts else ""
    t0 = time.perf_counter()
    D = R.encode(model, texts, cache_name=f"emb_{dataset}{nobc}_{model}").astype(np.float32)
    print(f"  embed corpus: {time.perf_counter() - t0:.0f}s, shape {D.shape}")
    # Mã hoá trước mọi câu hỏi: để giải phóng được model embedding khỏi GPU trước khi nạp reranker.
    t0 = time.perf_counter()
    Q = R.encode(model, [R.expand_abbreviations(q) if abbr else q for q in queries]).astype(np.float32)
    print(f"  mã hoá câu hỏi: {1000 * (time.perf_counter() - t0) / len(queries):.1f} ms/câu (không tính vào ms/câu bên dưới)")
    Q = dict(zip(queries, Q))
    return lambda q: D @ Q[q]


def article_ranking(idx: np.ndarray, keys: list[str]) -> list[str]:
    seen, out = set(), []
    for i in idx:
        if keys[i] not in seen:
            seen.add(keys[i])
            out.append(keys[i])
    return out


def bootstrap_ci(x: np.ndarray, n: int = 1000, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), size=(n, len(x)))].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def evaluate(cfg: str, dataset: str, keys, texts, nobc, qs) -> dict:
    search = make_searcher(cfg, dataset, nobc if "nobc" in cfg else texts, [q[1] for q in qs])
    per_q, rr, h1, h5, h10, rec, lat = {}, [], [], [], [], [], []
    for qid, text, relevant, gold in qs:
        t0 = time.perf_counter()
        ranked = article_ranking(R.top_k(search(text), DEPTH), keys)
        lat.append(time.perf_counter() - t0)
        rank = next((i + 1 for i, k in enumerate(ranked) if k in relevant), None)
        per_q[qid] = rank
        rr.append(1 / rank if rank and rank <= 10 else 0.0)
        h1.append(rank == 1)
        h5.append(bool(rank and rank <= 5))
        h10.append(bool(rank and rank <= 10))
        rec.append(len(gold & set(ranked[:10])) / len(gold))
    rr = np.array(rr)
    return {
        "n": len(qs), "hit@1": np.mean(h1), "hit@5": np.mean(h5), "hit@10": np.mean(h10),
        "mrr@10": rr.mean(), "mrr@10_ci": bootstrap_ci(rr), "recall@10": np.mean(rec),
        "ms_per_query": 1000 * np.mean(lat), "ranks": per_q,
    }


def paired(a: dict, b: dict) -> tuple[int, int, int]:
    """Số câu b tốt hơn / bằng / kém a (theo reciprocal rank@10)."""
    def rr(r):
        return 1 / r if r and r <= 10 else 0.0
    w = t = l = 0
    for q in a["ranks"]:
        x, y = rr(a["ranks"][q]), rr(b["ranks"][q])
        w, t, l = w + (y > x), t + (y == x), l + (y < x)
    return w, t, l


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=["zalo", "dev"], default="dev")
    ap.add_argument("--configs", default=",".join(DEFAULT))
    args = ap.parse_args()
    cfgs = args.configs.split(",")

    data = load_dataset(args.dataset)
    out_path = RESULTS / f"retrieval_{args.dataset}.json"
    results = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}
    for cfg in cfgs:
        print(f"[{cfg}]")
        r = evaluate(cfg, args.dataset, *data)
        # Đọc lại ngay trước khi ghi: cho phép chạy song song 2 tiến trình (GPU + CPU) cùng dataset.
        results = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}
        results[cfg] = r
        RESULTS.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(results, ensure_ascii=False, indent=1, default=float), encoding="utf-8")

    print(f"\n{args.dataset}: {len(data[3])} câu, {len(data[0])} tài liệu\n")
    print("| Config | Hit@1 | Hit@5 | Hit@10 | MRR@10 (95% CI) | Recall@10 | ms/câu | so với dòng trên (thắng/hoà/thua) |")
    print("|---|---|---|---|---|---|---|---|")
    prev = None
    for cfg in cfgs:
        r = results[cfg]
        lo, hi = r["mrr@10_ci"]
        cmp = "/".join(map(str, paired(results[prev], r))) if prev else "–"
        print(f"| {cfg} | {r['hit@1']:.3f} | {r['hit@5']:.3f} | {r['hit@10']:.3f} | {r['mrr@10']:.3f} "
              f"({lo:.3f}–{hi:.3f}) | {r['recall@10']:.3f} | {r['ms_per_query']:.1f} | {cmp} |")
        prev = cfg


if __name__ == "__main__":
    main()
