"""Khoá các bẫy parse đã gặp ở dữ liệu thật. Chạy: python tests/test_ingest.py"""
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from ingest import chunk_article, parse_articles, pdf_to_lines  # noqa: E402
from vn_text import normalize  # noqa: E402


def test_normalize():
    assert normalize("hoà giải, Hoà, thuỷ, khoẻ") == "hòa giải, Hòa, thủy, khỏe"
    assert normalize("hoàn thành, quý, quỹ, thuyền") == "hoàn thành, quý, quỹ, thuyền"  # vần đóng / qu: giữ nguyên
    assert normalize(unicodedata.normalize("NFD", "Điều")) == "Điều"
    assert normalize("  a   b ") == "a b"


def test_pdf_to_lines(monkeypatch=None):
    """Ghép dòng PDF: tiêu đề Điều dài bị ngắt dòng, bỏ số trang và dấu ký số; đoạn kết thúc ở dòng ngắn."""
    import pypdf
    page = type("P", (), {"extract_text": lambda self: "\n".join([
        "16", "Điều 3. Hình thức xử phạt, biện pháp khắc phục hậu quả, thời hiệu",
        "xử phạt vi phạm hành chính", "Nghị định này quy định về hành vi vi phạm hành chính, hình thức",
        "xử phạt.", "1. Phạt tiền từ 20.000.000 đồng đến 25.000.000 đồng đối với người sử dụng",
        "lao động:", "a) Giữ bản chính giấy tờ;", "abc2-20/07/2026 13:43:42-abc2"])})()
    orig = pypdf.PdfReader
    pypdf.PdfReader = lambda path: type("R", (), {"pages": [page]})()
    try:
        assert pdf_to_lines("x.pdf") == [
            "Điều 3. Hình thức xử phạt, biện pháp khắc phục hậu quả, thời hiệu xử phạt vi phạm hành chính",
            "Nghị định này quy định về hành vi vi phạm hành chính, hình thức xử phạt.",
            "1. Phạt tiền từ 20.000.000 đồng đến 25.000.000 đồng đối với người sử dụng lao động:",
            "a) Giữ bản chính giấy tờ;"]
    finally:
        pypdf.PdfReader = orig


def test_parse_articles():
    lines = [
        "QUỐC HỘI", "Chương I", "NHỮNG QUY ĐỊNH", "CHUNG",
        "Điều 1. Phạm vi", "1.", "Nội dung khoản 1",            # số khoản đứng riêng dòng
        "Điêu 2. Đối tượng",                                       # lỗi gõ dấu có thật trong Luật BHXH 2024
        "Sửa đổi Điều 32 như sau:", "Điều 32. Trích luật khác",   # trích dẫn: không được mở Điều mới
        "Điều 3. Hiệu lực", "Luật này có hiệu lực./.",
        "TM. CHÍNH PHỦ", "Điều 4. Sau chữ ký",
    ]
    arts = parse_articles(lines)
    assert [a["dieu"] for a in arts] == [1, 2, 3]
    assert arts[0]["chuong"] == "I" and arts[0]["chuong_title"] == "Những quy định chung"
    assert arts[0]["lines"] == ["1. Nội dung khoản 1"]
    assert "Điều 32. Trích luật khác" in arts[1]["lines"]
    assert arts[2]["lines"] == ["Luật này có hiệu lực./."]


def test_chunk_split_by_diem_keeps_intro():
    filler = " ".join(["từ"] * 140)
    art = {"chuong": "II", "chuong_title": "Xử phạt", "muc": None, "muc_title": None,
           "dieu": 7, "title": "Vi phạm về tiền lương",
           "lines": ["1. Phạt tiền từ 10.000.000 đồng đến 15.000.000 đồng khi có một trong các hành vi sau:",
                     f"a) Hành vi A {filler};", f"b) Hành vi B {filler};", f"c) Hành vi C {filler}.",
                     "2. Khoản ngắn."]}
    doc = {"id": "X", "so_ky_hieu": "1/2022/NĐ-CP", "short_name": "NĐ X"}
    cs = chunk_article(doc, art, {})
    assert [c["chunk_id"] for c in cs] == ["X:7:k1.a", "X:7:k1.b", "X:7:k1.c", "X:7:k2"], [c["chunk_id"] for c in cs]
    assert all("Phạt tiền từ 10.000.000 đồng" in c["text"] for c in cs[:3])  # dòng dẫn được lặp lại
    assert cs[1]["breadcrumb"].endswith("Điều 7. Vi phạm về tiền lương > Khoản 1, điểm b")


def test_refs():
    from ingest import _refs
    doc = {"id": "N"}
    aliases = {"Bộ luật Lao động": "B"}
    text = ("không đúng quy định tại các điều 35, 36 và 37 của Bộ luật Lao động; "
            "theo khoản 2 Điều 38 Nghị định này; Điều 8 của Nghị định số 115/2015/NĐ-CP")
    assert _refs(text, doc, aliases, dieu=1) == ["B:35", "B:36", "B:37", "N:38", "?:8"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)


def test_formula_images():
    """Ảnh công thức đã chép tay -> chữ; ảnh lạ và công thức thiếu hẳn ("như sau:" rồi "Trong đó:") -> dấu hiệu thiếu."""
    import base64
    from ingest import MISSING_FORMULA, html_to_lines
    img = lambda b: f'<p><img src="data:image/png;base64,{base64.b64encode(b).decode()}"></p>'
    assert html_to_lines("<p>được tính như sau:</p>" + img(b"x") + "<p>Trong đó:</p>") == \
        ["được tính như sau:", MISSING_FORMULA, "Trong đó:"]
    assert html_to_lines("<p>được tính như sau:</p><p>Trong đó:</p><p>a) x;</p>") == \
        ["được tính như sau:", MISSING_FORMULA, "Trong đó:", "a) x;"]
    png = Path(__file__).resolve().parent.parent / "data" / "raw" / "152668.html"
    if png.exists():  # data/raw không có trong git
        lines = html_to_lines(png.read_text(encoding="utf-8"))
        assert sum(x.startswith("Tiền lương làm thêm giờ vào ban đêm = (") for x in lines) == 1
