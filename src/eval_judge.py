"""LLM-judge cho câu trả lời RAG: faithfulness (theo mệnh đề) + answer relevance (1–5).

  python src/eval_judge.py --dataset test --configs V5,V4

Judge = Groq gpt-oss-120b, khác provider với model sinh (Gemini) để giảm thiên vị tự chấm.
Gói miễn phí Groq: 100 request/ngày/model, 8.000 token/phút (đọc từ response header 17/12/2026),
nên script chạy tiếp được từ chỗ dừng: kết quả lưu từng dòng ở eval/results/judge_{dataset}_{config}.jsonl.
Không chấm câu bị từ chối (không có mệnh đề nào để chấm), tiết kiệm quota.
"""
import argparse
import json
import time

import numpy as np

import llm

ROOT = llm.ROOT
PROMPT = """Bạn là người chấm câu trả lời của một trợ lý pháp luật. Chỉ dựa vào TRÍCH ĐOẠN, không dùng hiểu biết riêng.

TRÍCH ĐOẠN:
{context}

CÂU HỎI: {question}

CÂU TRẢ LỜI:
{answer}

Việc cần làm:
1. Tách câu trả lời thành các mệnh đề thông tin (bỏ qua câu chào, câu dẫn). Với mỗi mệnh đề, ghi "supported": true nếu trích đoạn
   hỗ trợ trực tiếp (kể cả phép tính đúng từ số liệu trong trích đoạn và câu hỏi), false nếu không có căn cứ, sai, hoặc tính sai.
2. Chấm "relevance" từ 1 đến 5: 5 = trả lời đúng trọng tâm và đủ ý; 3 = có liên quan nhưng thiếu ý chính; 1 = lạc đề.
Trả về JSON: {{"claims": [{{"claim": "...", "supported": true}}], "relevance": 5}}"""


def judge_one(question: str, answer: str, chunk_ids: list[str], chunks: dict) -> dict:
    context = "\n\n".join(f"[{chunks[i]['doc_id']}:{chunks[i]['dieu']}]\n{chunks[i]['text']}" for i in chunk_ids)
    r = llm.chat([{"role": "user", "content": PROMPT.format(context=context, question=question, answer=answer)}],
                 *llm.JUDGE, json_mode=True)
    out = json.loads(r["text"])
    claims = out.get("claims", [])
    return {"claims": claims, "relevance": out.get("relevance"), "tokens": r["usage"].get("total_tokens", 0),
            "faithfulness": sum(bool(c.get("supported")) for c in claims) / len(claims) if claims else None}


def run(dataset: str, cfg: str, limit: int) -> list[dict]:
    chunks = {c["chunk_id"]: c for c in map(json.loads, (ROOT / "data" / "chunks.jsonl").open(encoding="utf-8"))}
    qs = {q["id"]: q for q in map(json.loads, (ROOT / "eval" / ("dev_set.jsonl" if dataset == "dev" else "testset.jsonl"))
                                  .open(encoding="utf-8"))}
    rows = [json.loads(x) for x in (ROOT / "eval" / "results" / f"rag_{dataset}_{cfg}.jsonl").open(encoding="utf-8")]
    path = ROOT / "eval" / "results" / f"judge_{dataset}_{cfg}.jsonl"
    done = {json.loads(x)["id"]: json.loads(x) for x in path.open(encoding="utf-8")} if path.exists() else {}
    n_calls = 0
    with path.open("a", encoding="utf-8") as f:
        for r in rows:
            if r["id"] in done or r["citations"]["refused"] or not qs[r["id"]]["answerable"] or n_calls >= limit:
                continue
            j = {"id": r["id"], **judge_one(r["question"], r["answer"], r["chunks"], chunks)}
            n_calls += 1
            f.write(json.dumps(j, ensure_ascii=False) + "\n")
            f.flush()
            done[r["id"]] = j
            print(f"  {cfg} {r['id']} faith={j['faithfulness']} rel={j['relevance']} tokens={j['tokens']}")
            time.sleep(20)  # ~8.000 token/phút, mỗi lần chấm ~2.500 token -> tối đa ~3 lần/phút
    return list(done.values())


def kappa(a: list[int], b: list[int]) -> float:
    """Cohen's kappa cho 2 người chấm nhãn 0/1: đồng thuận đã trừ phần trùng do ngẫu nhiên."""
    a, b = np.array(a), np.array(b)
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")  # cả hai chỉ dùng 1 nhãn: kappa không xác định


def agreement(dataset: str = "test", cfg: str = "V5") -> None:
    """So nhãn người (eval/human_labels.csv) với judge trên cùng câu trả lời."""
    import csv
    human = {r["id"]: r for r in csv.DictReader((ROOT / "eval" / "human_labels.csv").open(encoding="utf-8-sig"))
             if r["faithful"].strip()}
    judge = {j["id"]: j for j in map(json.loads, (ROOT / "eval" / "results" / f"judge_{dataset}_{cfg}.jsonl")
                                     .open(encoding="utf-8"))}
    ids = [i for i in human if i in judge and judge[i]["faithfulness"] is not None]
    h = [int(human[i]["faithful"]) for i in ids]
    j = [int(judge[i]["faithfulness"] == 1) for i in ids]
    dr = np.array([abs(int(human[i]["relevance"]) - judge[i]["relevance"]) for i in ids])
    print(f"n={len(ids)} | faithful: đồng thuận {np.mean(np.array(h) == np.array(j)):.2f}, kappa {kappa(h, j):.2f} "
          f"(người: {np.mean(h):.2f} có căn cứ, judge: {np.mean(j):.2f}) | relevance: trùng {np.mean(dr == 0):.2f}, "
          f"lệch ≤1 {np.mean(dr <= 1):.2f}")
    for i in ids:
        if h[ids.index(i)] != j[ids.index(i)]:
            print(f"  lệch {i}: người={human[i]['faithful']} judge={judge[i]['faithfulness']:.2f} {human[i]['ghi_chu']}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=["dev", "test"], default="test")
    ap.add_argument("--configs", default="V5,V4")
    ap.add_argument("--limit", type=int, default=90, help="số lần gọi judge tối đa mỗi config trong lần chạy này")
    ap.add_argument("--agreement", action="store_true", help="so judge với nhãn người trong eval/human_labels.csv")
    args = ap.parse_args()
    if args.agreement:
        return agreement(args.dataset, args.configs.split(",")[0])
    print(f"\n| Config | n chấm | Faithfulness (TB mệnh đề) | Câu trả lời 100% có căn cứ | Relevance TB |\n|---|---|---|---|---|")
    for cfg in args.configs.split(","):
        js = [j for j in run(args.dataset, cfg, args.limit) if j["faithfulness"] is not None]
        f = np.array([j["faithfulness"] for j in js])
        print(f"| {cfg} | {len(js)} | {f.mean():.3f} | {(f == 1).mean():.2f} | {np.mean([j['relevance'] for j in js]):.2f} |")


if __name__ == "__main__":
    main()
