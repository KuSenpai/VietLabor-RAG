"""Chạy RAG end-to-end trên dev/test và tính các metric chấm bằng code (không cần LLM-judge).

  python src/eval_rag.py --dataset dev --configs V4,V5
  python src/eval_rag.py --dataset test --configs V4,V5      # chỉ chạy khi đã chốt cấu hình trên dev

V6f là bộ chấm, dùng --configs V6d,V6e --cached-only để chấm lại. V6e bật Calculation Guard. Các phiên bản cũ giữ nguyên cách sinh câu trả lời.
V4 = hybrid RRF (không rerank), V5 = V4 + rerank top-20. Cả hai: viết lại câu hỏi không dấu, top-5 chunk.
V6 = agent (src/agent.py) trên retriever V5, từ chối bằng code khi điểm rerank thấp; V6b = không chặn theo điểm,
bắt tìm lại 1 lần trước khi từ chối (thiết kế sau khi xem lỗi V6 trên test). V6b-nr = V6b không rerank
(cấu hình chạy trên HF Space CPU). Hit@5 xét 5 chunk đầu, Hit toàn bộ xét mọi chunk của câu hỏi.
Câu trả lời lưu từng dòng ở eval/results/rag_{dataset}_{config}.jsonl; chạy lại thì bỏ qua câu đã có
(API miễn phí hay 429/503 giữa chừng).
"""
import argparse
import json
import re

import numpy as np

import agent
from numeric import number_correct
import rag

ROOT = rag.R.CACHE.parent.parent
FILES = {"dev": ROOT / "eval" / "dev_set.jsonl", "test": ROOT / "eval" / "testset.jsonl",
         "holdout": ROOT / "eval" / "holdout.jsonl",  # soạn sau khi chốt V6b, chạy 1 lần để kiểm chứng
         "fines": ROOT / "eval" / "fines.jsonl"}  # 4 câu mức phạt công ty, soạn sau khi phát hiện lỗi Điều 7 (tuần 6)
CONFIGS = {"V4": {"rerank_n": 0}, "V5": {"rerank_n": 20}}


def numbers(text: str) -> set[int]:
    """Các số nguyên trong câu trả lời, bỏ dấu phân cách nghìn: '27.000.000 đồng' -> 27000000."""
    return {int(re.sub(r"[.,\s]", "", m)) for m in re.findall(r"\d{1,3}(?:[.,\s]\d{3})+|\d+", text)}


def run(dataset: str, cfg: str, cached_only: bool = False) -> tuple[list[dict], list[dict]]:
    if cfg not in {*CONFIGS, "V6", "V6b", "V6b-nr", "V6c", "V6d", "V6e", "V6e-nr"}:
        raise ValueError(f"Cấu hình không hỗ trợ: {cfg}")
    qs = [json.loads(x) for x in FILES[dataset].open(encoding="utf-8")]
    path = ROOT / "eval" / "results" / f"rag_{dataset}_{cfg}.jsonl"
    done = {json.loads(x)["id"]: json.loads(x) for x in path.open(encoding="utf-8")} if path.exists() else {}
    missing = [q["id"] for q in qs if (cached_only and q["id"] not in done)
               or (q["id"] in done and done[q["id"]]["question"] != q["question"])]
    if missing:
        raise ValueError(f"{cfg}: thiếu kết quả hoặc câu hỏi đã thay đổi: {missing}")
    if cached_only or all(q["id"] in done for q in qs):
        return [done[q["id"]] for q in qs], qs
    rag.search("khởi động", rerank_n=0 if cfg.endswith("-nr") else CONFIGS.get(cfg, {}).get("rerank_n", 20))  # nạp model trước, để latency không tính lần nạp đầu
    with path.open("a", encoding="utf-8") as f:
        for q in qs:
            if q["id"] in done:
                continue
            out = (agent.answer(q["question"], hard_refuse=cfg == "V6", calculation_guard=cfg.removesuffix("-nr") == "V6e",
                                rerank_n=0 if cfg.endswith("-nr") else 20)
                   if cfg.startswith("V6")
                   else rag.answer(q["question"], **CONFIGS[cfg]))
            r = {"id": q["id"], "type": q["type"], **out}
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            done[q["id"]] = r
            print(f"  {cfg} {q['id']} {r['seconds']['total']:.1f}s cite={len(r['citations']['valid'])}/"
                  f"{len(r['citations']['valid']) + len(r['citations']['invalid'])} refused={r['citations']['refused']}")
    return [done[q["id"]] for q in qs], qs


def per_question(rows: list[dict], qs: list[dict]) -> list[dict]:
    """Metric từng câu (None = không áp dụng cho câu đó); metrics() và compare() dùng chung."""
    chunks = {c["chunk_id"]: c for c in map(json.loads, (ROOT / "data" / "chunks.jsonl").open(encoding="utf-8"))}
    out = []
    for r, q in zip(rows, qs):
        # Chunk bị tách sau khi chạy (152668:57:k2 -> k2.a-b, k2.c khi thêm công thức) -> lấy các chunk con.
        got = [x for i in r["chunks"] for x in ([chunks[i]] if i in chunks else
                                                [v for k, v in chunks.items() if k.startswith(i + ".")])]
        c = rag.check_citations(r["answer"], got)  # chấm lại theo bộ kiểm tra hiện tại
        m = dict.fromkeys(["hit", "hit@5", "cited", "cvalid", "cprec", "refuse_ok", "false_refuse", "num_ok"])
        m.update(id=q["id"], type=q["type"], number_present=None)
        if not q["answerable"]:
            m["refuse_ok"] = c["refused"]
        else:
            m["false_refuse"] = c["refused"]
            rel = {f"{g['doc_id']}:{g['dieu']}" for g in q["gold"] + q.get("acceptable", [])}
            # Agent lưu chunk theo thứ tự gặp, bắt đầu bằng 5 kết quả lần tìm đầu.
            matches = [":".join(ch.split(":")[:2]) in rel for ch in r["chunks"]]
            m["hit@5"] = any(matches[:5])
            m["hit"] = any(matches)
            n_all = len(c["valid"]) + len(c["invalid"])
            m["cited"] = n_all > 0
            if n_all:
                m["cvalid"] = len(c["valid"]) / n_all
                m["cprec"] = sum(":".join(v.split(":")[:2]) in rel for v in c["valid"]) / n_all
            if q.get("expected_number") is not None:
                m["num_ok"] = not c["refused"] and number_correct(r["answer"], q)
                m["number_present"] = q["expected_number"] in numbers(r["answer"])
        out.append(m)
    return out


def _mean(per, key):
    x = [m[key] for m in per if m[key] is not None]
    return float(np.mean(x)) if x else float("nan")


def metrics(rows: list[dict], qs: list[dict]) -> dict:
    per = per_question(rows, qs)
    t = np.array([r["seconds"]["total"] for r in rows])
    return {"n": len(rows), "hit@5": _mean(per, "hit@5"), "hit_all": _mean(per, "hit"), "has_citation": _mean(per, "cited"),
            "citation_valid": _mean(per, "cvalid"), "citation_in_gold": _mean(per, "cprec"),
            "refusal_acc": _mean(per, "refuse_ok"), "false_refusal": _mean(per, "false_refuse"),
            "number_correct": _mean(per, "num_ok"), "n_number": sum(m["num_ok"] is not None for m in per),
            "p50_s": float(np.percentile(t, 50)), "p95_s": float(np.percentile(t, 95)),
            "tokens": float(np.mean([r["tokens"] for r in rows])), "llm_calls": float(np.mean([r["llm_calls"] for r in rows])),
            "by_type": {ty: {k: _mean([m for m in per if m["type"] == ty], k) for k in ("hit", "false_refuse", "num_ok", "cprec", "refuse_ok")}
                        for ty in dict.fromkeys(m["type"] for m in per)}}


def compare(a: list[dict], b: list[dict], n: int = 2000, seed: int = 0) -> dict:
    """Chênh lệch b - a theo cặp câu, 95% bootstrap CI (lấy mẫu lại các câu có metric ở cả hai bên)."""
    rng, out = np.random.default_rng(seed), {}
    for k in ("hit", "false_refuse", "num_ok", "cprec", "refuse_ok"):
        d = np.array([float(y[k]) - float(x[k]) for x, y in zip(a, b) if x[k] is not None and y[k] is not None])
        if len(d):
            boot = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
            out[k] = {"n": len(d), "diff": float(d.mean()), "ci": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                      "win/tie/loss": [int((d > 0).sum()), int((d == 0).sum()), int((d < 0).sum())]}  # = tăng/bằng/giảm
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=list(FILES), default="dev")
    ap.add_argument("--configs", default="V4,V5")
    ap.add_argument("--cached-only", action="store_true", help="Chỉ chấm kết quả đã lưu, không gọi API")
    args = ap.parse_args()
    res, per = {}, {}
    for cfg in args.configs.split(","):
        rows, qs = run(args.dataset, cfg, args.cached_only)
        res[cfg], per[cfg] = metrics(rows, qs), per_question(rows, qs)
    print(f"\n{args.dataset}\n| Config | Hit@5 | Hit toàn bộ | Có trích dẫn | Trích dẫn hợp lệ | Trích dẫn trúng gold | Từ chối đúng | "
          f"Từ chối nhầm | Số đúng | p50 / p95 (s) | token/câu | LLM call/câu |")
    print("|---" * 12 + "|")
    for cfg, m in res.items():
        print(f"| {cfg} | {m['hit@5']:.2f} | {m['hit_all']:.2f} | {m['has_citation']:.2f} | {m['citation_valid']:.2f} | {m['citation_in_gold']:.2f} | "
              f"{m['refusal_acc']:.2f} | {m['false_refusal']:.2f} | {m['number_correct']:.2f} (n={m['n_number']}) | "
              f"{m['p50_s']:.1f} / {m['p95_s']:.1f} | {m['tokens']:.0f} | {m['llm_calls']:.2f} |")
    print("\nTheo loại câu: Hit toàn bộ | Từ chối nhầm | Số đúng | Trích dẫn trúng gold | Từ chối đúng")
    for cfg, m in res.items():
        for ty, v in m["by_type"].items():
            print(f"  {cfg} {ty:14} " + " | ".join(f"{x:.2f}" for x in v.values()))
    pairs = ([("V5", c) for c in per if c.startswith("V6")] + [(c[:-3], c) for c in per if c.endswith("-nr")]
             + [("V6d", "V6e")] * ("V6e" in per)
             + [("V6b", "V6c")] * ("V6c" in per))
    for base, new in [(a, b) for a, b in pairs if a in per]:  # V6* so với V5; bản -nr so với bản có rerank
        res[f"{new}_vs_{base}"] = compare(per[base], per[new])
        for k, v in res[f"{new}_vs_{base}"].items():  # tăng/bằng/giảm của giá trị metric (từ chối nhầm tăng là xấu)
            print(f"  {new} - {base} {k:12} n={v['n']:2} diff={v['diff']:+.2f} CI [{v['ci'][0]:+.2f}, {v['ci'][1]:+.2f}] "
                  f"tăng/bằng/giảm {v['win/tie/loss']}")
    out = ROOT / "eval" / "results" / f"rag_{args.dataset}_metrics_v6f.json"
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    # Chỉ số không áp dụng cho một nhóm được lưu là null để tạo JSON hợp lệ.
    data = json.loads(json.dumps({**old, **res}), parse_constant=lambda _: None)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    main()
