"""Chuẩn hoá văn bản tiếng Việt: Unicode NFC + thống nhất vị trí dấu thanh.

Dùng chung cho corpus (lúc ingest) và query (lúc truy vấn): hai bên phải
chuẩn hoá giống hệt nhau, nếu không BM25 sẽ coi "hoà" và "hòa" là hai từ khác nhau.
"""
import re
import unicodedata

# Thứ tự dấu: huyền, sắc, hỏi, ngã, nặng.
_TONED = {
    "a": "àáảãạ", "e": "èéẻẽẹ", "y": "ỳýỷỹỵ",
    "o": "òóỏõọ", "u": "ùúủũụ",
}


def _build_map() -> dict[str, str]:
    """Kiểu mới -> kiểu cũ cho vần mở oa, oe, uy: 'oà' -> 'òa', 'uỷ' -> 'ủy'.

    Chọn kiểu cũ vì đa số corpus dùng kiểu này ('thỏa' 411 lần, 'thoả' 3 lần).
    """
    m = {}
    for first, second in (("o", "a"), ("o", "e"), ("u", "y")):
        for t in range(5):
            new, old = first + _TONED[second][t], _TONED[first][t] + second
            m[new] = old
            m[new.capitalize()] = old.capitalize()
            m[new.upper()] = old.upper()
    return m


_TONE_MAP = _build_map()
# Chỉ áp khi vần kết thúc âm tiết (vần mở). Với vần đóng như "hoàn", "thuyền"
# thì dấu đặt ở nguyên âm thứ hai theo cả hai kiểu, không được đổi.
# Bỏ qua "qu" + y ("quý", "quỹ"): ở đây "u" thuộc phụ âm đầu.
_TONE_RE = re.compile(
    r"(?<![qQ])(" + "|".join(sorted(map(re.escape, _TONE_MAP), key=len, reverse=True)) + r")(?!\w)"
)


def normalize(text: str) -> str:
    """NFC + thống nhất vị trí dấu + gộp khoảng trắng trong từng dòng."""
    text = unicodedata.normalize("NFC", text)
    text = _TONE_RE.sub(lambda m: _TONE_MAP[m.group(1)], text)
    return "\n".join(re.sub(r"[ \t ]+", " ", line).strip() for line in text.split("\n"))
