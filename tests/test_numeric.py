"""Kiểm tra bộ chấm thời lượng V6f, độc lập với agent và API."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import eval_rag
from numeric import duration_answer, number_correct


@pytest.mark.parametrize("dataset, qid", [("test", "t44"), ("holdout", "h08"), ("holdout", "h14")])
def test_saved_answers(dataset, qid):
    for config in ("V6d", "V6e"):
        rows, questions = eval_rag.run(dataset, config, cached_only=True)
        row, q = next((r, q) for r, q in zip(rows, questions) if q["id"] == qid)
        assert number_correct(row["answer"], q)
        assert not number_correct(row["answer"], {**q, "expected_number": q["expected_number"] + 1})


@pytest.mark.parametrize("question, text, unit, expected", [
    ("Nghỉ mấy tháng?", "Tổng cộng 9 tháng (8 tháng cơ bản cộng thêm 1 tháng).", "tháng", 9),
    ("Được nghỉ thêm mấy tháng?", "Tổng cộng 9 tháng (8 tháng cơ bản cộng thêm 1 tháng).", "tháng", 1),
    ("Được nghỉ mấy ngày?", "Trong 90 ngày đầu tiên, bạn được nghỉ 8 ngày làm việc.", "ngày", 8),
    ("Được nghỉ mấy ngày?", "Được nghỉ 8 ngày trong vòng 90 ngày.", "ngày", 8),
    ("Thời hạn sử dụng?", "Được nghỉ 8 ngày. Thời hạn sử dụng là 90 ngày.", "ngày", 90),
    ("Thời hạn thanh toán?", "Trường hợp đặc biệt có thể kéo dài đến 40 ngày. Thời hạn là 16 ngày. Do đó, phải trả đúng hạn.", "ngày", 16),
    ("Có thể gia hạn bao lâu?", "Thời hạn 16 ngày. Trường hợp đặc biệt kéo dài tới 40 ngày.", "ngày", 40),
    ("Nghỉ mấy ngày?", "Được nghỉ 8 ngày. Đáp số: 6 ngày.", "ngày", 6),
    ("Nghỉ mấy ngày?", "Được nghỉ 8 ngày. Đáp số: 8 tháng.", "ngày", None),
    ("Nghỉ mấy ngày?", "Ví dụ khác (ví dụ 12 ngày).", "ngày", None),
    ("Nghỉ mấy ngày?", "Có thể là 7 ngày hoặc 9 ngày.", "ngày", None),
    ("Nghỉ mấy ngày?", "Được nghỉ 12 ngày làm việc. Tổng số ngày nghỉ: 12 + 3 = 15 ngày.", "ngày", 15),
])
def test_duration_context(question, text, unit, expected):
    assert duration_answer(text, unit, question) == expected
