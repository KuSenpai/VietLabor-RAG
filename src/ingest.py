"""Tuần 1: tải văn bản, chuẩn hoá, parse Chương/Mục/Điều/Khoản, chunk.

Chạy:  python src/ingest.py
Vào:   data/documents.json (danh sách văn bản chọn tay)
Ra:    data/raw/{id}.html, data/metadata.json, data/chunks.jsonl + bảng thống kê in ra màn hình

Nguồn: bản crawl vbpl.vn trên Hugging Face (CC-BY-4.0), ghim theo commit để tái lập được.
vbpl.vn chặn truy cập tự động (HTTP 403) nên không crawl trực tiếp.
Văn bản chưa có trong dataset (khai báo "pdf" trong documents.json): tải PDF có lớp chữ từ cổng
thông tin nhà nước, kiểm tra sha256, trích chữ bằng pypdf.
"""
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

from vn_text import normalize

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
HF_REPO = "th1nhng0/vietnamese-legal-documents"
HF_REV = "8977887f17be2defae4c5171d55562e1cde7d695"  # bản ngày 2026-08-08

# Đếm âm tiết thay cho token. Đo ở tuần 2 bằng tokenizer XLM-R: 1,14 token/âm tiết
# -> 300 âm tiết ≈ 340 token; thân chunk p95 = 335, max 651 token. Breadcrumb thêm ~51 token (median).
MAX_WORDS = 300

# Quan hệ chỉ mang tính tham khảo, không ảnh hưởng hiệu lực -> bỏ cho metadata gọn.
_SKIP_REL = {"Căn cứ", "Văn bản căn cứ", "Dẫn chiếu", "Văn bản dẫn chiếu"}


# ---------- 1. Tải dữ liệu ----------

def fetch_raw(ids: list[str]) -> None:
    """Đọc theo vùng (HTTP range) file content.parquet 784 MB, chỉ lấy các văn bản cần."""
    want = {i for i in ids if not (RAW / f"{i}.html").exists()}
    if not want:
        return
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem

    path = f"datasets/{HF_REPO}@{HF_REV}/data/content.parquet"
    pf = pq.ParquetFile(HfFileSystem().open(path, block_size=4 << 20))
    for g in range(pf.metadata.num_row_groups):
        col = pf.read_row_group(g, columns=["id"]).column("id").to_pylist()
        hits = [k for k, x in enumerate(col) if x in want]
        if hits:
            html = pf.read_row_group(g, columns=["content_html"]).column("content_html")
            for k in hits:
                (RAW / f"{col[k]}.html").write_text(html[k].as_py(), encoding="utf-8")
                want.discard(col[k])
        if not want:
            return
    sys.exit(f"Không tìm thấy nội dung cho id: {sorted(want)}")


def build_metadata(docs: list[dict]) -> dict:
    """Metadata + quan hệ (sửa đổi, thay thế, hết hiệu lực...) cho từng văn bản đã chọn."""
    import pandas as pd
    from huggingface_hub import hf_hub_download

    def load(name):
        return pd.read_parquet(hf_hub_download(HF_REPO, name, repo_type="dataset", revision=HF_REV))

    meta = load("data/metadata.parquet").set_index("id")
    rel = load("data/relationships.parquet")
    rel = rel[~rel.relationship.isin(_SKIP_REL)]

    def row(i):
        r = meta.loc[i]
        return {k: (None if pd.isna(v) else v) for k, v in r.items()}

    out = {}
    for d in docs:
        i = d["id"]
        if "pdf" in d:  # văn bản ngoài dataset: metadata khai báo tay trong documents.json
            out[i] = {**d["meta"], "id": i, "so_ky_hieu": d["so_ky_hieu"], "short_name": d["short_name"],
                      "aliases": d["aliases"], "status_source": "khai báo tay", "relations": d.get("relations", []),
                      "source": {k: v for k, v in d["pdf"].items() if k != "file"}}
            continue
        m = row(i)
        relations = []
        # Hướng quan hệ giữ nguyên như nguồn; ngữ nghĩa in/out của nguồn CHƯA được kiểm chứng.
        for direction, a, b in (("out", "doc_id", "other_doc_id"), ("in", "other_doc_id", "doc_id")):
            for _, r in rel[rel[a] == i].iterrows():
                o = r[b]
                om = row(o) if o in meta.index else {}
                relations.append({
                    "direction": direction, "relationship": r.relationship, "other_id": o,
                    "other_so_ky_hieu": om.get("so_ky_hieu"), "other_title": om.get("title"),
                    "other_status": om.get("tinh_trang_hieu_luc"),
                })
        m.update(id=i, short_name=d["short_name"], aliases=d["aliases"],
                 status_source=m["tinh_trang_hieu_luc"], relations=relations)
        if ov := d.get("status_override"):
            m.update({k: v for k, v in ov.items() if k != "note"}, status_note=ov["note"])
        out[i] = m
    return out


def fetch_pdf(src: dict) -> Path:
    """Tải PDF (nếu chưa có) và kiểm tra sha256 để chắc là đúng bản đã đối chiếu."""
    path = ROOT / src["file"]
    if not path.exists():
        import urllib.request
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(src["url"], headers={"User-Agent": "python-client"})
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != src["sha256"]:
        sys.exit(f"sha256 không khớp: {path}")
    return path


# ---------- 2. HTML/PDF -> dòng văn bản ----------

_BLOCK = ["p", "div", "tr", "li", "table", "br", "h1", "h2", "h3", "h4", "h5", "h6"]
_BREAK = "\x00"


# Công thức trong HTML nguồn là ảnh PNG base64, get_text bỏ mất. Chép tay từ ảnh, khoá theo sha1 của ảnh.
_FORMULAS = {
    "39e4a0a4a769": "Tiền lương làm việc vào ban đêm = (Tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường"
                    " + Tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường x Mức ít nhất 30%)"
                    " x Số giờ làm việc vào ban đêm",
    "2f453418fe1a": "Tiền lương làm việc vào ban đêm = (Đơn giá tiền lương sản phẩm của ngày làm việc bình thường"
                    " + Đơn giá tiền lương sản phẩm của ngày làm việc bình thường x Mức ít nhất 30%)"
                    " x Số sản phẩm làm vào ban đêm",
    "2e206621b6fa": "Tiền lương làm thêm giờ vào ban đêm = (Đơn giá tiền lương sản phẩm của ngày làm việc bình thường"
                    " x Mức ít nhất 150% hoặc 200% hoặc 300% + Đơn giá tiền lương sản phẩm của ngày làm việc bình thường"
                    " x Mức ít nhất 30% + 20% x Đơn giá tiền lương sản phẩm vào ban ngày của ngày làm việc bình thường"
                    " hoặc của ngày nghỉ hằng tuần hoặc của ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương)"
                    " x Số sản phẩm làm thêm vào ban đêm",
}
MISSING_FORMULA = "[Công thức có trong văn bản gốc nhưng bị thiếu trong bản số hóa]"


def _formula(img) -> str:
    src = img.get("src", "")
    if not src.startswith("data:image"):
        return ""
    h = hashlib.sha1(base64.b64decode(src.split(",", 1)[1])).hexdigest()[:12]
    return _FORMULAS.get(h, MISSING_FORMULA)


def html_to_lines(html: str) -> list[str]:
    """Xuống dòng theo thẻ khối, không theo từng text node.

    HTML nguồn đã được prettify: text node bên trong <span> chứa cả '\\n' và thụt lề,
    nên get_text('\\n') cắt "một số điều" thành 3 dòng. Ở đây coi mọi khoảng trắng
    là dấu cách, chỉ ngắt dòng ở ranh giới thẻ khối.
    """
    soup = BeautifulSoup(html, "html.parser")
    for img in soup.find_all("img"):
        img.replace_with(_formula(img))
    for t in soup.find_all(["td", "th"]):
        t.append(" | ")
    for t in soup.find_all(_BLOCK):
        t.insert_before(_BREAK)
        t.insert_after(_BREAK)
    text = re.sub(r"\s+", " ", soup.get_text(""))
    lines = [y for x in text.split(_BREAK) if (y := normalize(x).strip(" |"))]
    # "...như sau:" rồi "Trong đó:" ngay sau = công thức bị thiếu hẳn trong nguồn (khoản 1 Điều 57 NĐ 145).
    return [y for i, x in enumerate(lines)
            for y in ([x, MISSING_FORMULA] if x.endswith(":") and lines[i + 1:i + 2] == ["Trong đó:"] else [x])]


# Dòng PDF bị ngắt theo bề rộng trang. Mở đoạn mới chỉ khi dòng bắt đầu bằng mốc cấu trúc
# hoặc là dòng IN HOA (tiêu đề); còn lại nối vào đoạn trước.
_PDF_START = re.compile(r"^(Chương\s+[IVXLC]+\b|Mục\s+\d+\b|Điều\s+\d+\.|\d+\.\s|[a-zđ]\d?\)\s|Nơi nhận\b|(TM|KT)\.\s)")
_PDF_NOISE = re.compile(r"^\d{1,3}$|^\S*-\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}-")  # số trang, dấu ký số của cổng


def pdf_to_lines(path: Path) -> list[str]:
    from pypdf import PdfReader  # PDF bản dự phòng có mã hoá AES (chỉ khoá quyền) -> cần thêm gói cryptography
    raw = [x.strip() for page in PdfReader(path).pages for x in page.extract_text().split("\n")]
    out, prev = [], ""
    for x in raw:
        if not x or _PDF_NOISE.match(x):
            continue
        # Văn bản căn đều: dòng ngắn (< 55 ký tự, dòng đầy ~70) là dòng cuối đoạn.
        # ponytail: ngưỡng đo trên NĐ 283/2026; PDF khác bề rộng trang thì đo lại.
        if (not out or _PDF_START.match(x) or len(prev) < 55
                or (x.isupper() and len(x) > 3) or out[-1].isupper()):
            out.append(x)
        else:
            out[-1] += " " + x
        prev = x
    return [normalize(x) for x in out]


# ---------- 3. Parse cấu trúc ----------

# Nhận cả lỗi gõ dấu trong nguồn: Luật BHXH 2024 có tiêu đề "Điêu 38." (thiếu dấu huyền).
_DIEU_WORD = r"Đi[eêềếểễệ]u"
DIEU = re.compile(rf"^{_DIEU_WORD}\s+(\d+)\s*[.:]\s*(.*)$", re.IGNORECASE)
DIEU_LOOSE = re.compile(rf"^{_DIEU_WORD}\s+(\d+)", re.IGNORECASE)
CHUONG = re.compile(r"^Chương\s+([IVXLC]+)\b\.?\s*(.*)$", re.IGNORECASE)
MUC = re.compile(r"^Mục\s+(\d+)\b\.?\s*(.*)$")
KHOAN = re.compile(r"^(\d+)\.\s")
LONE_MARK = re.compile(r"\d+\.|[a-zđ]\)")
# Hết phần thân văn bản: nơi nhận, khối chữ ký, phụ lục (mẫu biểu).
END = re.compile(r"^(Nơi nhận\b|(PHỤ LỤC|Phụ lục)(\s+[IVXLC\d]+)?\s*$|(PHỤ LỤC|Phụ lục)\s*[IVXLC\d]*\s*\(Kèm theo"
                 r"|(Bộ luật|Luật) này (đã )?được Quốc hội"
                 r"|(TM|KT)\.\s|(CHỦ TỊCH QUỐC HỘI|BỘ TRƯỞNG|THỦ TƯỚNG|PHÓ THỦ TƯỚNG)\s*$)")


_PROPER = ("Việt Nam",)  # tên riêng gặp trong tiêu đề IN HOA của corpus


def _title(s: str) -> str:
    """'NHỮNG QUY ĐỊNH CHUNG' -> 'Những quy định chung', giữ hoa tên riêng."""
    if not s.isupper():
        return s
    s = s.capitalize()
    for p in _PROPER:
        s = re.sub(re.escape(p), p, s, flags=re.IGNORECASE)
    return s


def parse_articles(lines: list[str]) -> list[dict]:
    """Tách văn bản thành các Điều, kèm Chương/Mục hiện hành.

    Quy tắc chống cắt sai: một dòng "Điều N." chỉ mở Điều mới khi N = Điều trước + 1.
    Ví dụ Điều 219 BLLĐ trích nguyên văn "Điều 32." của Bộ luật Tố tụng dân sự:
    dòng đó vẫn thuộc Điều 219.
    """
    merged: list[str] = []
    for line in lines:  # "1." hoặc "a)" đứng riêng một dòng -> gộp với dòng sau
        if merged and LONE_MARK.fullmatch(merged[-1]):
            merged[-1] += " " + line
        else:
            merged.append(line)

    arts: list[dict] = []
    ctx = {"chuong": None, "chuong_title": None, "muc": None, "muc_title": None}
    # Tiêu đề nằm ở (các) dòng kế tiếp: "Chương IV" / "HÀNH VI VI PHẠM, ... MỨC XỬ PHẠT VÀ" / "BIỆN PHÁP ..."
    # Tiêu đề Chương/Mục có thể kéo dài nhiều dòng -> gom tới heading kế tiếp; tiêu đề Điều chỉ 1 dòng.
    pending, buf = None, []
    for line in merged:
        if arts and END.match(line):
            break
        is_heading = DIEU.match(line) or CHUONG.match(line) or MUC.match(line)
        if pending and not is_heading:
            buf.append(line)
            target = arts[-1] if pending == "title" else ctx
            target[pending] = _title(" ".join(buf))
            if pending == "title":
                pending = None
            continue
        pending = None
        if m := CHUONG.match(line):
            ctx.update(chuong=m.group(1).upper(), chuong_title=_title(m.group(2)) or None,
                       muc=None, muc_title=None)
            pending, buf = (None if m.group(2) else "chuong_title"), []
            continue
        if m := MUC.match(line):
            ctx.update(muc=int(m.group(1)), muc_title=_title(m.group(2)) or None)
            pending, buf = (None if m.group(2) else "muc_title"), []
            continue
        m = DIEU.match(line)
        if m and int(m.group(1)) == (arts[-1]["dieu"] + 1 if arts else 1):
            arts.append({**ctx, "dieu": int(m.group(1)), "title": m.group(2), "lines": []})
            pending, buf = (None if m.group(2) else "title"), []
            continue
        if arts:
            arts[-1]["lines"].append(line)
            if line.endswith("./."):  # quy ước kết thúc phần nội dung văn bản
                break
    return arts


# ---------- 4. Chunk ----------

def _words(lines) -> int:
    return sum(len(x.split()) for x in lines)


def _split_units(lines: list[str]) -> list[tuple]:
    """[(số khoản | None cho phần dẫn, [dòng])]. Khoản mới chỉ khi số tăng đúng 1."""
    units, last = [], 0
    for line in lines:
        m = KHOAN.match(line)
        if m and int(m.group(1)) == last + 1:
            last = int(m.group(1))
            units.append((last, [line]))
        elif units:
            units[-1][1].append(line)
        else:
            units.append((None, [line]))
    return units


def _refs(text: str, doc: dict, aliases: dict, dieu: int) -> list[str]:
    """Tham chiếu chéo "Điều N" -> ["doc_id:N"]; tham chiếu tới văn bản ngoài corpus -> "?:N".

    ponytail: heuristic theo cụm "của <tên văn bản>" ngay sau; nghị định ghi "khoản 4 Điều 21"
    (ngụ ý của BLLĐ) sẽ bị gán nhầm vào chính nghị định. Agent đọc được ngữ cảnh nên chấp nhận.
    """
    out = []
    # Cả dạng số nhiều: "các điều 35, 36 và 37 của Bộ luật này"
    for m in re.finditer(r"[Đđ]iều\s+(\d+(?:\s*(?:,|và|hoặc)\s*\d+)*)", text):
        tail = text[m.end():m.end() + 90]
        target = doc["id"]
        c = re.match(r"\s*(của|tại)\s+(.*)", tail)
        if c and not re.match(r"(Bộ luật|Luật|Nghị định|Thông tư) này", c.group(2)):
            hit = next((i for name, i in aliases.items() if c.group(2).startswith(name)), None)
            if hit:
                target = hit
            elif re.match(r"(Bộ luật|Luật|Nghị định|Thông tư|Nghị quyết|Quyết định)\b", c.group(2)):
                target = "?"
        for num in re.findall(r"\d+", m.group(1)):
            ref = f"{target}:{num}"
            if ref != f"{doc['id']}:{dieu}" and ref not in out:
                out.append(ref)
    return out


DIEM = re.compile(r"^([a-zđ])\)\s")


def _pack(items: list[tuple], budget: int) -> list[list[tuple]]:
    """Gom tham lam các (nhãn, [dòng]) liên tiếp sao cho mỗi nhóm <= budget âm tiết."""
    groups, cur = [], []
    for it in items:
        if cur and _words(l for _, ls in cur for l in ls) + _words(it[1]) > budget:
            groups.append(cur)
            cur = []
        cur.append(it)
    return groups + [cur] if cur else groups


def _split_diem(lines: list[str]) -> tuple[list[str], list[tuple]] | None:
    """Khoản -> (dòng dẫn, [(điểm, [dòng])]); None nếu không có ít nhất 2 điểm."""
    intro, pts = [], []
    for line in lines:
        if m := DIEM.match(line):
            pts.append((m.group(1), [line]))
        elif pts:
            pts[-1][1].append(line)
        else:
            intro.append(line)
    return (intro, pts) if len(pts) >= 2 else None


def chunk_article(doc: dict, art: dict, aliases: dict) -> list[dict]:
    """1 Điều = 1 chunk. Điều dài hơn MAX_WORDS -> gom các Khoản liên tiếp.
    Một Khoản đơn lẻ vẫn quá dài -> tách theo Điểm, LẶP LẠI dòng dẫn của Khoản ở mỗi phần
    (vd. "1. Phạt tiền từ 10.000.000 đồng đến 15.000.000 đồng khi có một trong các hành vi sau đây:"),
    vì thông tin quan trọng (mức phạt, điều kiện) thường nằm ở dòng dẫn.
    """
    units = _split_units(art["lines"]) or [(None, [])]
    # Mỗi phần: (danh sách khoản, (điểm đầu, điểm cuối) | None, [dòng])
    parts, small = [], []

    def flush():
        for g in _pack(small, MAX_WORDS):
            parts.append(([k for k, _ in g if k], None, [l for _, ls in g for l in ls]))
        small.clear()

    for k, ls in units:
        sd = _split_diem(ls) if _words(ls) > MAX_WORDS else None
        if not sd:
            small.append((k, ls))
            continue
        flush()
        intro, pts = sd
        for g in _pack(pts, max(MAX_WORDS - _words(intro), 50)):
            parts.append(([k] if k else [], (g[0][0], g[-1][0]), intro + [l for _, x in g for l in x]))
    flush()

    crumbs = [doc["short_name"]]
    if art["chuong"]:
        crumbs.append(f"Chương {art['chuong']}. {art['chuong_title'] or ''}".strip(". "))
    if art["muc"]:
        crumbs.append(f"Mục {art['muc']}. {art['muc_title'] or ''}".strip(". "))
    crumbs.append(f"Điều {art['dieu']}. {art['title']}".strip(". "))

    chunks = []
    for khoan, diem, lines in parts:
        suffix, label = "", ""
        if len(parts) > 1:
            if not khoan:
                suffix, label = ":intro", ""
            else:
                rng = str(khoan[0]) if khoan[0] == khoan[-1] else f"{khoan[0]}-{khoan[-1]}"
                suffix, label = f":k{rng}", f" > Khoản {rng.replace('-', '–')}"
                if diem:
                    d = diem[0] if diem[0] == diem[1] else f"{diem[0]}-{diem[1]}"
                    suffix, label = f"{suffix}.{d}", f"{label}, điểm {d.replace('-', '–')}"
        crumb = " > ".join(crumbs) + label
        body = "\n".join(lines)
        chunks.append({
            "chunk_id": f"{doc['id']}:{art['dieu']}{suffix}",
            "doc_id": doc["id"], "so_ky_hieu": doc["so_ky_hieu"],
            "chuong": art["chuong"], "muc": art["muc"],
            "dieu": art["dieu"], "dieu_title": art["title"], "khoan": khoan,
            "diem": list(diem) if diem else None,
            "breadcrumb": crumb,
            "text": crumb + "\n" + body,
            "n_words": _words([body]),
            "refs": _refs(body, doc, aliases, art["dieu"]),
        })
    return chunks


# ---------- main ----------

def main() -> None:
    docs = json.loads((DATA / "documents.json").read_text(encoding="utf-8"))
    RAW.mkdir(parents=True, exist_ok=True)
    fetch_raw([d["id"] for d in docs if "pdf" not in d])

    meta = build_metadata(docs)
    (DATA / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    aliases = {a: d["id"] for d in docs for a in d["aliases"]}
    chunks, rows = [], []
    for d in docs:
        lines = (pdf_to_lines(fetch_pdf(d["pdf"])) if "pdf" in d
                 else html_to_lines((RAW / f"{d['id']}.html").read_text(encoding="utf-8")))
        arts = parse_articles(lines)
        max_seen = max(int(m.group(1)) for x in lines if (m := DIEU_LOOSE.match(x)))
        cs = [c for a in arts for c in chunk_article(d, a, aliases)]
        chunks += cs
        n = [c["n_words"] for c in cs]
        rows.append((d["so_ky_hieu"], len(arts), max_seen, len(cs), sum(n) // len(n), max(n),
                     sum(x > MAX_WORDS for x in n), meta[d["id"]]["tinh_trang_hieu_luc"]))

    with (DATA / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    print("| Văn bản | Điều parse | Điều lớn nhất thấy | Chunk | Âm tiết TB | Max | > MAX_WORDS | Hiệu lực |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        flag = "" if r[1] == r[2] else " ⚠️"
        print(f"| {r[0]} | {r[1]}{flag} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} | {r[7]} |")
    n = [c["n_words"] for c in chunks]
    print(f"\nTổng: {len(docs)} văn bản, {len(chunks)} chunk, âm tiết TB {sum(n) // len(n)}, "
          f"max {max(n)}, {sum(x > MAX_WORDS for x in n)} chunk vượt {MAX_WORDS}")


if __name__ == "__main__":
    main()
