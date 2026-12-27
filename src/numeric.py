"""V6e: nhận diện phép tính và đọc kết luận có đơn vị, độc lập với đáp án chuẩn."""
import re
from decimal import Decimal

NUMBER = r"(?<![\d.,])(?:\d{1,3}(?:[. ]\d{3})+|\d+)(?:,\d+)?"
UNIT = r"(?:triệu(?: đồng)?|đồng|vnd|đ|ngày|tháng|giờ|phút|năm|phần trăm)\b|%"
QUANTITY = re.compile(rf"({NUMBER})\s*({UNIT})")
RANGE = re.compile(rf"({NUMBER})\s*({UNIT})?\s*(?:đến|tới|[-–—])\s*({NUMBER})\s*({UNIT})")
FINAL = re.compile(r"(?:đáp số|kết quả(?: cuối cùng)?|kết luận|tổng cộng|như vậy|do đó|vì vậy)\b")


def calculation_unit(question: str) -> str | None:
    q = question.lower()
    if not re.search(r"bao nhiêu|mấy |tính |tổng cộng|bằng bao|được bao", q):
        return None
    if re.search(r"so với ngày thường|bao nhiêu (?:%|phần trăm)|tỷ lệ phần trăm", q):
        return "%"
    if re.search(r"\d+\s*năm", q) and re.search(r"phép năm|nghỉ (?:hằng|hàng) năm", q):
        return "ngày"
    if re.search(r"lương|trợ cấp|tiền|đơn giá|thanh toán|được trả", q) and re.search(
            r"\d[\d., ]*\s*(?:triệu|đồng|đ\b|vnd|nghìn|ngàn|k\b)", q):
        return "đồng"
    return None


def _value(number, unit):
    n = Decimal(number.replace(".", "").replace(" ", "").replace(",", "."))
    if unit.startswith("triệu"):
        return n * 1_000_000, "đồng"
    return n, {"vnd": "đồng", "đ": "đồng", "phần trăm": "%"}.get(unit, unit)


def conclusion(text: str, unit: str, *, interval=False, condition=None):
    """Đọc giá trị trước khi so với gold. Ưu tiên kết luận rõ, bỏ toán hạng và mã trích dẫn."""
    text = re.sub(r"\[[^\]]*\]|\*\*|__", "", text.lower().replace("\xa0", " "))
    text = re.sub(r"[ \t]+", " ", text)
    markers = list(re.finditer(r"\bđáp số\b", text)) or list(FINAL.finditer(text))
    if markers:
        text = text[markers[-1].end():]
    if not interval and not condition and not markers:
        # Ưu tiên câu có kết quả tính khi các dòng sau chỉ là ghi chú.
        text = re.split(r"\n\s*(?:lưu ý|ghi chú)\s*:", text)[0]
    if condition:
        lines = [line for line in text.splitlines() if condition in line and QUANTITY.search(line)]
        if lines:
            text = lines[-1]
    if interval:
        pairs = []
        for m in RANGE.finditer(text):
            low, u = _value(m[1], m[2] or m[4])
            high, v = _value(m[3], m[4])
            if u == v == unit:
                pairs.append((low, high))
        return pairs[-1] if pairs else None

    candidates = []
    for line in text.splitlines():
        # Chỉ đọc vế kết quả, bỏ số ở phần giải thích ngoại lệ trong ngoặc.
        line = re.sub(r"\((?:trừ|ngoại trừ|ví dụ)[^)]*\)", "", line)
        line = line.rsplit("=", 1)[-1]
        for m in QUANTITY.finditer(line):
            value, u = _value(*m.groups())
            if u != unit or re.match(r"\s*(?:[+×*/-]|x\b)\s*\d", line[m.end():]):
                continue
            candidates.append(value)
    return candidates[-1] if candidates else None


def percentage_total(text: str):
    """Đọc tổng các tỷ lệ có dấu %, kể cả thành phần dạng a% × b%."""
    p = r"\d+(?:[.,]\d+)?\s*%"
    term = rf"{p}(?:\s*[x×*]\s*{p})?"
    for line in reversed(text.replace("**", "").splitlines()):
        if "=" not in line:
            continue
        left = line.split("=")[0]
        if re.search(r"\([^)]*\+", left):
            continue  # Không bỏ ngoặc nếu có thể làm thay đổi thứ tự phép tính.
        left = re.sub(r"[()]", "", left)
        match = re.search(rf"({term}(?:\s*\+\s*{term})+)\s*$", left)
        if not match or re.search(r"[\d%+*/×−-]\s*$", left[:match.start()]):
            continue
        total = Decimal(0)
        for part in match[1].split("+"):
            factors = [Decimal(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", part)]
            total += factors[0] if len(factors) == 1 else factors[0] * factors[1] / 100
        return total
    return None


def calculation_issue(text: str, unit: str | None, results: list) -> str | None:
    if not unit:
        return None
    value = conclusion(text, unit)
    if value is None:
        return "Thiếu đáp số hoặc đơn vị"
    if unit == "%":
        total = percentage_total(text)
        if total is not None and total != value:
            return "Tổng không khớp phép tính trong lời giải. Với a% của b%, nhập a/100*b"
    if not results:
        return "Chưa có phép tính thành công"
    if len(QUANTITY.findall(text.lower())) > 1 and not (FINAL.search(text.lower()) or "=" in text):
        return "Thiếu kết luận rõ ràng sau các bước tính"
    if value != Decimal(str(results[-1])):
        return "Đáp số không khớp với calculate"
    return None


def number_correct(text: str, question: dict) -> bool:
    upper = question.get("expected_upper")
    actual = conclusion(text, question["expected_unit"], interval=upper is not None,
                        condition=question.get("expected_condition"))
    expected = question["expected_number"]
    return actual == (expected if upper is None else (expected, upper))
