"""Guard V6e và bộ chấm ngoại tuyến V6f. Chọn giá trị trước khi đối chiếu đáp án."""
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


def _duration_role(text: str) -> str:
    """Phân biệt số ngày/tháng chính với phần tăng thêm, cửa sổ sử dụng và ngoại lệ."""
    if re.search(r"đặc biệt|ngoại lệ|kéo dài|gia hạn", text):
        return "extension"
    if re.search(r"đầu tiên|nằm trong|trong (?:vòng|khoảng thời gian)|thời hạn sử dụng", text):
        return "window"
    if re.search(r"(?:nghỉ|cộng|tăng|hưởng) thêm|tăng bao nhiêu", text):
        return "extra"
    return "main"


def duration_answer(text: str, unit: str, question: str, condition=None):
    """V6f chỉ dùng khi chấm offline. Không nhận id hay giá trị đáp án chuẩn."""
    clean = re.sub(r"\[[^\]]*\]|\*\*|__", "", text.lower().replace("\xa0", " "))
    # Đáp số tường minh thay thế mọi giá trị trước đó, kể cả khi sai đơn vị.
    explicit = list(re.finditer(r"\b(?:đáp số|kết quả cuối cùng|kết luận)\b", clean))
    if explicit:
        clean = clean[explicit[-1].end():]
    target = _duration_role(question.lower())
    # Tách phần giải thích trong ngoặc khỏi câu chính trước khi xét vai trò.
    clean = re.sub(r"\((?:ví dụ|chẳng hạn)[^)]*\)", "", clean)
    clean = re.sub(r"\(([^()]*)\)", r"\n\1\n", clean)
    ranked = []
    for clause in re.split(r"[;\n]|[.!?](?=\s|$)", clean):
        result_start = clause.rfind("=") + 1
        matches = list(QUANTITY.finditer(clause, result_start))
        for i, m in enumerate(matches):
            if m[2] != unit:
                continue
            before = clause[matches[i-1].end() if i else 0:m.start()]
            after = clause[m.end():matches[i+1].start() if i+1 < len(matches) else None]
            if re.match(r"\s*(?:[+×*/-]|x\b)\s*$", after) and i + 1 < len(matches):
                continue
            # Khi hai số kề nhau, "cộng thêm", "trong vòng" thuộc số sau.
            context = before.rsplit(",", 1)[-1]
            if i + 1 == len(matches):
                context += " " + after.split(",", 1)[0]
            elif after.strip().startswith("đầu tiên"):
                context += " đầu tiên"
            total = re.search(r"tổng (?:cộng|số|thời gian)|tất cả|cộng lại", before)
            role = "main" if total else _duration_role(context)
            if role != target:
                continue
            score = 4 if result_start else 0
            if condition and condition in clause:
                score += 8
            if total:
                score += 4
            if re.search(r"được nghỉ|nghỉ việc hưởng|thời hạn|báo trước|nghỉ phép", before):
                score += 2
            if re.match(r"\s*làm việc", after):
                score += 1
            if re.search(r"do đó|như vậy|vì vậy", before):
                score += 4
            ranked.append((score, _value(*m.groups())[0]))
    if not ranked:
        return None
    best = max(score for score, _ in ranked)
    choices = {value for score, value in ranked if score == best}
    return choices.pop() if len(choices) == 1 else None


def scored_answer(text: str, question: dict):
    unit = question["expected_unit"]
    condition = question.get("expected_condition")
    interval = question.get("expected_upper") is not None
    if unit in {"ngày", "tháng"} and not interval:
        return duration_answer(text, unit, question.get("question", ""), condition)
    return conclusion(text, unit, interval=interval, condition=condition)


def number_correct(text: str, question: dict) -> bool:
    upper = question.get("expected_upper")
    actual = scored_answer(text, question)
    expected = question["expected_number"]
    return actual == (expected if upper is None else (expected, upper))
