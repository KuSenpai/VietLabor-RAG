"""Đối chiếu V6d/V6e từ trace đã lưu, không gọi mô hình."""
import json

import eval_rag
from numeric import calculation_unit


def audit(dataset):
    old, qs = eval_rag.run(dataset, "V6d", cached_only=True)
    new, _ = eval_rag.run(dataset, "V6e", cached_only=True)
    before = eval_rag.per_question(old, qs)
    after = eval_rag.per_question(new, qs)
    cases = []
    for q, r, a, b in zip(qs, new, before, after, strict=True):
        events = [s for s in r["trace"] if s["kind"] == "guard"]
        retry = [s["input"] for s in events if s["name"] == "calculation_retry"]
        blocked = [s["input"] for s in events if s["name"] == "calculation_unverified"]
        cases.append({
            "id": q["id"], "answerable": q["answerable"],
            "unit": calculation_unit(r["query"]), "retry": retry, "blocked": blocked,
            "false_refusal_v6d": a["false_refuse"], "false_refusal_v6e": b["false_refuse"],
            "num_v6d": a["num_ok"], "num_v6e": b["num_ok"],
        })
    return cases


if __name__ == "__main__":
    cases = audit("test") + audit("holdout")
    for label, select in {
        "unit": lambda c: c["unit"],
        "retry": lambda c: c["retry"],
        "blocked": lambda c: c["blocked"],
        "blocked_answerable": lambda c: c["blocked"] and c["answerable"],
        "false_refusal": lambda c: c["false_refusal_v6e"],
        "new_false_refusal": lambda c: c["false_refusal_v6e"] and not c["false_refusal_v6d"],
        "num_gain": lambda c: c["num_v6e"] and not c["num_v6d"],
        "num_loss": lambda c: c["num_v6d"] and not c["num_v6e"],
    }.items():
        ids = [c["id"] for c in cases if select(c)]
        print(label, len(ids), *ids)
    print(json.dumps([c for c in cases if c["retry"] or c["blocked"]], ensure_ascii=False, indent=2))
