"""Sinh câu hỏi single-hop ứng viên cho test set: LLM đọc 1 chunk ngẫu nhiên (seed cố định),
đặt câu hỏi kiểu người dân hỏi. Chunk nguồn = gold. Đầu ra cần lọc tay trước khi vào eval/testset.jsonl.

Chạy: python src/gen_questions.py 30  -> eval/candidates_single_hop.jsonl
"""
import json
import random
import sys

import llm
import retrieval as R

ROOT = R.CACHE.parent.parent
PROMPT = """Đây là một trích đoạn văn bản pháp luật lao động Việt Nam:

{text}

Hãy đặt MỘT câu hỏi mà người lao động hoặc chủ doanh nghiệp bình thường có thể hỏi, và chỉ trích đoạn này trả lời được.
Yêu cầu:
- Diễn đạt bằng lời người dân, KHÔNG chép nguyên cụm từ dài trong văn bản, không nhắc số điều/khoản.
- Nếu trích đoạn chỉ là thủ tục hành chính nội bộ, định nghĩa phạm vi, hiệu lực thi hành, hoặc không có thông tin hữu ích cho người dân, đặt "ok": false.
Trả về JSON: {{"ok": true/false, "question": "...", "answer": "câu trả lời ngắn dựa trên trích đoạn"}}"""


def main(n: int) -> None:
    chunks = [json.loads(x) for x in (ROOT / "data" / "chunks.jsonl").open(encoding="utf-8")]
    dev_gold = {f"{g['doc_id']}:{g['dieu']}" for line in (ROOT / "eval" / "dev_set.jsonl").open(encoding="utf-8")
                for g in json.loads(line)["gold"]}
    pool = [c for c in chunks if f"{c['doc_id']}:{c['dieu']}" not in dev_gold and c["n_words"] >= 40]
    out = (ROOT / "eval" / "candidates_single_hop.jsonl").open("w", encoding="utf-8")
    for i, c in enumerate(random.Random(42).sample(pool, n)):
        r = llm.chat([{"role": "user", "content": PROMPT.format(text=c["text"])}], json_mode=True, temperature=0.7)
        try:
            q = json.loads(r["text"])
        except json.JSONDecodeError:
            q = {"ok": False, "question": r["text"][:200], "answer": ""}
        row = {"chunk_id": c["chunk_id"], "gold": [{"doc_id": c["doc_id"], "dieu": c["dieu"]}], **q}
        out.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(i, c["chunk_id"], q.get("ok"), q.get("question", "")[:90])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
