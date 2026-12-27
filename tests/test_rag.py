import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag import check_citations, needs_rewrite  # noqa: E402


def test_check_citations():
    chunks = [{"doc_id": "139264", "dieu": 35, "khoan": [1, 2],
               "text": "1. Một\nc) Điểm c\nd) Điểm d\nd1) Chi tiết\n2. Hai"}, {"doc_id": "139264", "dieu": 25, "khoan": []}]
    r = check_citations("Nghỉ [139264:35:2], điểm [139264:35:1:c], thử việc [139264:25] [Câu hỏi]; "
                        "sai khoản [139264:35:9], sai điều [139264:99], sai cú pháp [139264:35:k2].", chunks)
    assert r["valid"] == ["139264:35:2", "139264:35:1:c", "139264:25"]
    assert r["invalid"] == ["139264:35:9", "139264:99", "139264:35:k2"]
    r = check_citations("Gộp [139264:35:2, 139264:25], khoảng [139264:35:1–2], điểm con [139264:35:1:d:d1], [139264:35:1–9]", chunks)
    assert r["valid"] == ["139264:35:2", "139264:25", "139264:35:1–2", "139264:35:1:d:d1"] and r["invalid"] == ["139264:35:1–9"]
    assert check_citations("Không tìm thấy căn cứ trong các văn bản.", chunks)["refused"]
    # văn bản thêm từ PDF có mã dạng "283-2026"
    r = check_citations("Phạt [283-2026:15:2] [283-2026:7]", chunks + [{"doc_id": "283-2026", "dieu": 15, "khoan": [2]}])
    assert r["valid"] == ["283-2026:15:2"] and r["invalid"] == ["283-2026:7"]


def test_needs_rewrite():
    assert needs_rewrite("NLĐ nghi viec ko bao truoc thi phai boi thuong gi cho cty")
    assert not needs_rewrite("Người lao động nghỉ việc không báo trước thì phải bồi thường gì?")


def test_compare():
    from eval_rag import compare
    a = [{"hit": h, "false_refuse": None, "num_ok": None, "cprec": None, "refuse_ok": None} for h in (True, False, False, True)]
    b = [{**x, "hit": True} for x in a]
    r = compare(a, b)["hit"]
    assert r["n"] == 4 and r["diff"] == 0.5 and r["win/tie/loss"] == [2, 2, 0] and 0 <= r["ci"][0] <= 0.5 <= r["ci"][1] <= 1
    assert "num_ok" not in compare(a, b)  # không câu nào có metric -> bỏ qua


def test_numbers():
    from eval_rag import numbers
    assert numbers("Tổng 27.000.000 đồng, 4,5 năm, 800.000đ và 14 ngày") >= {27000000, 800000, 14}


def test_kappa():
    from eval_judge import kappa
    assert kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0 and abs(kappa([1, 0, 1, 0], [1, 1, 0, 0])) < 1e-9


def test_static_md():
    from build_static import md
    h = md("Kết luận **có**:\n- Mức 60% [179273:39:1, 183939:3]\n   0,6 x 10 = 6\nHết.")
    assert "<strong>có</strong>" in h and h.count("<li>") == 1 and "<br>0,6 x 10 = 6</li>" in h
    assert 'href="#{q}-179273-39"' in h and 'href="#{q}-183939-3"' in h and h.endswith("<p>Hết.</p>")


def test_fine_note():
    from rag import fine_note
    assert "gấp 02 lần" in fine_note("283-2026", 43) and "riêng" not in fine_note("283-2026", 43)
    assert "riêng khoản 3" in fine_note("283-2026", 42)
    assert fine_note("283-2026", 9).startswith("mức phạt tiền ở Điều này là mức cho tổ chức")
    assert fine_note("283-2026", 58) == "" and fine_note("139264", 23) == ""  # thẩm quyền, văn bản khác: không gắn


def test_district_note():
    from rag import district_note
    assert "cấp xã" in district_note("139264", 211) and "129/2025" in district_note("139264", 211)
    assert district_note("139264", 202).startswith("chính quyền cấp huyện đã bãi bỏ") and "129" not in district_note("139264", 202)
    assert district_note("139264", 107) == ""


def test_citation_scope():
    chunks = [{"doc_id": "1", "dieu": 2, "khoan": [1, 3],
               "text": "1. Một\na) Nội dung\na1) Chi tiết\n3. Ba\nđ) Nội dung"}]
    r = check_citations("[1:2:1-3, 1:2:3-1, 1:2:3:a, 1:2:1:a2, 1:2:1:a:đ1, 1:2:3:đ, 1:2:1:a1]", chunks)
    assert r["valid"] == ["1:2:3:đ", "1:2:1:a1"]
    assert len(r["invalid"]) == 5


def test_empty_cache(tmp_path, monkeypatch):
    import rag
    import numpy as np
    (tmp_path / "chunks.jsonl").write_text('{"text":"abc"}', encoding="utf8")
    monkeypatch.setattr(rag.R, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(rag.R, "encode", lambda *a, **kw: np.ones((1, 2)))
    rag._index.__wrapped__()
    assert (tmp_path / "cache" / "tok_dev_bigram.pkl").exists()


def test_first_five_vs_all():
    from eval_rag import per_question
    row = {"chunks": [f"1:{i}" for i in range(1, 7)], "answer": ""}
    q = {"id": "q", "type": "test", "answerable": True, "gold": [{"doc_id": "1", "dieu": 6}]}
    m, = per_question([row], [q])
    assert m["hit"] and not m["hit@5"]


def test_final_number_and_unit():
    from numeric import number_correct
    q = {"expected_number": 390, "expected_unit": "%"}
    assert number_correct("300% + 30% + 60% = **390%** [1:2:3].", q)
    for bad in ["390% là số tạm tính. Kết luận: 320%", "390% + 10% = 400%", "Đáp số: 390 ngày",
                "Tổng cộng 390", "390,5%", "390% rồi tính tiếp. Đáp số: chưa rõ", "[390:1]"]:
        assert not number_correct(bad, q)
    assert number_correct("Đáp số: 8,5 triệu đồng", {"expected_unit": "đồng", "expected_number": 8500000})


def test_both_endpoints_required():
    from numeric import number_correct
    q = {"expected_unit": "đồng", "expected_number": 40000000, "expected_upper": 50000000}
    assert number_correct("Từ **40.000.000 đồng đến 50.000.000 đồng**.", q)
    assert number_correct("40–50 triệu đồng", q)
    assert not number_correct("40.000.000 đồng", q)
    assert not number_correct("Từ 40 triệu đến 60 triệu đồng", q)


def test_calculation_intent():
    from numeric import calculation_unit
    assert calculation_unit("Đơn giá ngày lễ bằng bao nhiêu so với ngày thường?") == "%"
    assert calculation_unit("Lương 5 triệu đồng, làm thêm được bao nhiêu?") == "đồng"
    assert calculation_unit("Thời gian làm thêm tối đa bao nhiêu giờ một tháng?") is None

def test_saved_numeric_labels_and_guard_example():
    import json
    from eval_rag import FILES, ROOT
    from numeric import number_correct, calculation_issue
    labels = {}
    for path in FILES.values():
        for q in map(json.loads, path.read_text(encoding="utf8").splitlines()):
            if q.get("expected_number") is not None:
                assert q["expected_unit"]
                labels[q["id"]] = q
    r = json.loads((ROOT / "eval/results/v6e_t15_example.json").read_text(encoding="utf8"))
    assert number_correct(r["answer"], labels["t15"])
    values = [json.loads(s["output"])["result"] for s in r["trace"] if s["name"] == "calculate"]
    assert calculation_issue(r["answer"], "%", values) is None
    assert not number_correct("Trợ cấp 12 ngày chỉ là ví dụ. Đáp số: 12 tháng", labels["t31"])
