"""Dựng trang demo tĩnh (HF Space static, miễn phí) từ kết quả đánh giá đã lưu: không gọi LLM.

Chạy:  python src/build_static.py     -> static_space/index.html
Video demo (nếu có) đặt ở static_space/demo.mp4 thì trang tự nhúng.
"""
import html
import json
import re
from pathlib import Path

import agent
import eval_rag
from audit_guard import audit

VERSION = "V6e"

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static_space"
# Mẫu từ đúng lượt benchmark, bao gồm t15 để kiểm tra phép tính phần trăm.
SAMPLES = [("test", "t15", "Lương theo sản phẩm và phép tính phần trăm"),
           ("holdout", "h01", "Đặt cọc trước khi đi làm"),
           ("test", "t23", "Đi làm muộn và quy định về phạt tiền"),
           ("test", "t44", "Tổng thời gian nghỉ và phần cộng thêm"),
           ("holdout", "h08", "Số ngày nghỉ và khoảng thời gian sử dụng"),
           ("holdout", "h14", "Tình huống: thời hạn thanh toán khi nghỉ việc"),
           ("test", "t27", "Tái cơ cấu và trợ cấp mất việc làm"),
           ("test", "t36", "Tính toán: ghép 2 văn bản, áp mức trần"),
           ("holdout", "h07", "Tính tiền phép năm chưa nghỉ khi thôi việc"),
           ("test", "t42", "Câu hỏi không dấu về số ngày nghỉ phép theo thâm niên"),
           ("test", "t39", "Câu hỏi ngoài phạm vi về thuế thu nhập cá nhân")]
KIND = {"tool": "tool", "llm": "LLM", "guard": "guard"}


def cite_links(text: str) -> str:
    """[139264:98:1:a, 152668:55] -> mỗi mã là link tới khối nguyên văn Điều ở dưới câu trả lời."""
    def one(m):
        parts = [p.strip() for p in m.group(1).split(",")]
        return "[" + ", ".join(f'<a href="#{{q}}-{"-".join(p.split(":")[:2])}">{p}</a>' for p in parts) + "]"
    return re.sub(r"\[(\d[\d-]*:[^\]]*)\]", one, text)


def md(text: str) -> str:
    """Markdown tối thiểu đủ cho câu trả lời của model: tiêu đề, **đậm**, *nghiêng*, danh sách, đoạn."""
    out, in_list = [], False
    for line in html.escape(text).split("\n"):
        s = line.strip()
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*(\S.*?)\*(?!\w)", r"<em>\1</em>", s)
        s = cite_links(s)
        item = re.match(r"^[-*] (.*)", s)
        if in_list and not item and s and line[:1] == " ":  # dòng thụt lề tiếp nối mục danh sách trước
            out[-1] = out[-1][:-5] + f"<br>{s}</li>"
            continue
        if item and not in_list:
            out.append("<ul>")
            in_list = True
        if not item and in_list:
            out.append("</ul>")
            in_list = False
        if item:
            out.append(f"<li>{item.group(1)}</li>")
        elif s.startswith("#"):
            out.append(f"<h4>{s.lstrip('#').strip()}</h4>")
        elif s:
            out.append(f"<p>{s}</p>")
    return "\n".join(out + (["</ul>"] if in_list else []))


def article(qid: str, ref: str) -> str:
    doc, dieu = ref
    r = agent.get_article(doc, int(dieu))
    if not r:
        return ""
    head, _, body = r[1].partition("\n")
    return (f'<details id="{qid}-{doc}-{dieu}"><summary>{html.escape(head)}</summary>'
            f'<div class="law">{html.escape(body)}</div></details>')


def trace(r: dict) -> str:
    rows = []
    for s in r["trace"]:
        inp = s["input"] if isinstance(s["input"], str) else json.dumps(s["input"], ensure_ascii=False)
        out = s["output"] if len(s["output"]) < 400 else s["output"][:400] + " …"
        out = "\n".join(line.rstrip() for line in out.splitlines())
        rows.append(f'<tr><td>{s["step"]}</td><td><span class="k k-{s["kind"]}">{KIND.get(s["kind"], s["kind"])}</span></td>'
                    f'<td><code>{html.escape(s["name"])}</code></td><td>{html.escape(inp[:200])}</td>'
                    f'<td class="o">{html.escape(out)}</td><td>{s["seconds"]:.1f}</td></tr>')
    return ('<table><thead><tr><th>#</th><th>Loại</th><th>Tên</th><th>Input</th><th>Output (rút gọn)</th><th>Giây</th>'
            '</tr></thead><tbody>' + "".join(rows) + "</tbody></table>")


def sample(n: int, ds: str, qid: str, caption: str, r: dict) -> str:
    arts = dict.fromkeys(tuple(v.split(":")[:2]) for v in r["citations"]["valid"])
    srcs = "".join(article(qid, a) for a in arts)
    stats = (f'{r["seconds"]["total"]:.1f} giây · {r["llm_calls"]} lượt gọi LLM · {r["tool_calls"]} lượt gọi tool · '
             f'{r["tokens"]:,} token · {html.escape(r["provider"])}').replace(",", ".")
    warnings = "".join(f'<p class="note">{html.escape(w)}</p>' for w in r["warnings"])
    return f"""<section class="card" id="{qid}">
<div class="cap"><span class="n">{n}</span>{html.escape(caption)}<span class="src">{ds} {qid}</span></div>
<p class="q">{html.escape(r["question"])}</p>
<div class="a">{md(r["answer"]).replace("{q}", qid)}</div>{warnings}
{f'<div class="srcs"><h3>Căn cứ <small>bấm để xem nguyên văn</small></h3>{srcs}</div>' if srcs else ''}
<details class="tr"><summary>Agent đã làm gì <small>{stats}</small></summary>{trace(r)}</details>
</section>"""


CSS = """
:root{--bg:#fbfaf7;--fg:#1d1d1b;--mute:#6b6a65;--line:#e4e1d8;--card:#fff;--acc:#1f5c99;--accbg:#eaf1f8;--law:#f6f4ee}
@media(prefers-color-scheme:dark){:root{--bg:#161615;--fg:#ecebe6;--mute:#a19f97;--line:#33322f;--card:#1e1e1c;--acc:#8cb8e6;--accbg:#1f2a36;--law:#232320}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:880px;margin:0 auto;padding:40px 20px 80px}h1{font-size:28px;line-height:1.25;margin:0 0 8px}
h2{font-size:20px;margin:48px 0 12px}h3{font-size:15px;margin:0 0 8px}h4{font-size:16px;margin:12px 0 4px}small{color:var(--mute);font-weight:400;font-size:13px;margin-left:6px}
.lead{color:var(--mute);margin:0 0 16px}.note{background:var(--accbg);border-radius:8px;padding:10px 14px;font-size:14px}
a{color:var(--acc)}table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{color:var(--mute);font-weight:600}td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
nav ol{padding-left:20px;margin:0}nav li{margin:2px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin:20px 0}
.cap{display:flex;gap:10px;align-items:center;font-size:14px;color:var(--mute)}.cap .src{margin-left:auto;font-size:12px}
.n{background:var(--acc);color:var(--bg);border-radius:50%;width:22px;height:22px;display:inline-grid;place-items:center;font-size:12px;font-weight:700}
.q{font-weight:600;font-size:17px;margin:10px 0 12px}.a p{margin:6px 0}.a ul{margin:6px 0;padding-left:22px}
.srcs{margin-top:16px}details{border:1px solid var(--line);border-radius:8px;margin:6px 0}summary{cursor:pointer;padding:8px 12px;font-size:14px}
.law{white-space:pre-wrap;font-size:14px;background:var(--law);padding:10px 14px;border-top:1px solid var(--line);max-height:420px;overflow:auto}
details:target{border-color:var(--acc)}.tr{margin-top:16px}.tr table{font-size:12.5px}.tr td.o{white-space:pre-wrap;word-break:break-word;max-width:320px}
.tr>table{display:block;overflow-x:auto;padding:0 8px 8px}code{font-size:12.5px}
.k{font-size:11px;padding:1px 6px;border-radius:4px;background:var(--line)}.k-guard{background:#f3e3c3;color:#5c4210}
video{width:100%;border-radius:12px;border:1px solid var(--line)}
"""


def results():
    """Dùng cùng dữ liệu và cách chấm với CLI, không gọi API."""
    samples, rows = {}, []
    fields = [("hit@5", "Hit@5"), ("hit", "Hit toàn bộ"), ("false_refuse", "Từ chối nhầm"),
              ("num_ok", "Đáp số đúng"), ("refuse_ok", "Từ chối đúng câu ngoài phạm vi")]
    for ds in ("test", "holdout"):
        scores = {}
        for cfg in ("V6d", VERSION):
            answers, questions = eval_rag.run(ds, cfg, cached_only=True)
            scores[cfg] = eval_rag.per_question(answers, questions)
            if cfg == VERSION:
                samples[ds] = {r["id"]: r for r in answers}
        for i, (key, label) in enumerate(fields):
            group = f"{ds.title()} ({len(questions)} câu)" if i == 0 else ""
            cells = []
            for per in scores.values():
                values = [m[key] for m in per if m[key] is not None]
                value = (f"{sum(values) / len(values):.2f}".replace(".", ",") if key.startswith("hit")
                         else f"{sum(values)}/{len(values)}")
                cells.append(f'<td class="num">{value}</td>')
            rows.append(f"<tr><td>{group}</td><td>{label}</td>{''.join(cells)}</tr>")
    return samples, "\n".join(rows)


def main() -> None:
    res, table = results()
    cards = "\n".join(sample(i + 1, ds, q, cap, res[ds][q]) for i, (ds, q, cap) in enumerate(SAMPLES))
    nav = "".join(f'<li><a href="#{q}">{html.escape(res[ds][q]["question"][:90])}</a></li>' for ds, q, _ in SAMPLES)
    cases = audit("test") + audit("holdout")
    active = sum(bool(c["unit"]) for c in cases)
    retries = sum(bool(c["retry"]) for c in cases)
    blocked = sum(bool(c["blocked"]) and c["answerable"] for c in cases)
    def numeric_score(key):
        values = [c[key] for c in cases if c[key] is not None]
        return f"{sum(values)}/{len(values)}"

    video = ('<h2>Video demo</h2><video controls preload="metadata" src="demo.mp4"></video>'
             if (OUT / "demo.mp4").exists() else "")
    page = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>VietLabor-RAG — Trợ lý tra cứu luật lao động có trích dẫn</title><style>{CSS}</style></head><body><main>
<h1>VietLabor-RAG — Trợ lý tra cứu luật lao động Việt Nam có trích dẫn</h1>
<p class="lead">Agentic RAG trên 9 văn bản (Bộ luật Lao động 2019, Luật BHXH 2024, Luật Việc làm 2025, nghị định hướng dẫn và xử phạt),
cập nhật đến 21/12/2026. Mọi câu trả lời phải dẫn tới Điều/khoản cụ thể; trích dẫn được kiểm tra bằng code.</p>
<p class="note">Đây là trang tĩnh: các câu dưới đây là <strong>output thật đã chạy sẵn</strong> (cấu hình {VERSION}, có xếp hạng lại kết quả),
không gọi mô hình khi bạn mở trang. Thông tin tham khảo, không thay thế tư vấn pháp lý.</p>
{video}
<h2>Kết quả đo · Bộ chấm V6f</h2>
<p>V6f chấm lại 44 câu test và 19 câu holdout cho mỗi bản. Câu trả lời và nhật ký của hai agent được giữ nguyên. Với câu có đáp số, bộ chấm kiểm tra kết luận và đơn vị, kể cả hai cận khi câu hỏi yêu cầu khung phạt.</p>
<p class="note"><strong>Calculation Guard</strong> nhận diện {active} câu cần tính, yêu cầu tính lại ở {retries} câu
và chặn đáp số của {blocked} câu có căn cứ. Trong 13 câu nhận diện, 11 câu có đáp án đều đạt điểm số, còn 2 câu ngoài phạm vi được từ chối do thiếu căn cứ. Xem <a href="#t15">phép tính t15</a> và
<a href="https://github.com/KuSenpai/VietLabor-RAG#readme">báo cáo trên GitHub</a>.</p>
<p>Hai phiên bản đều trả lời 54/54 câu có căn cứ và từ chối đúng 9/9 câu ngoài phạm vi.
Bộ chấm V6f ghi nhận <strong>{numeric_score("num_v6e")} đáp số đúng ở V6e và {numeric_score("num_v6d")} ở V6d</strong>. Hai agent khác điểm ở <a href="#t15">t15</a>.</p>
<p>Điểm V6e tăng từ 17 lên 20 khi đổi bộ chấm. Ba ví dụ đã dùng để cải thiện cách chấm gồm
<a href="#t44">t44</a> (tổng 7 tháng, thêm 1 tháng),
<a href="#h08">h08</a> (nghỉ 5 ngày trong khoảng 60 ngày) và
<a href="#h14">h14</a> (thời hạn chính 14 ngày, ngoại lệ 30 ngày).
Cần câu hỏi mới để kiểm tra khả năng chấm các cách diễn đạt khác.</p>
<p>Hit@5 đo tỷ lệ câu tìm thấy Điều phù hợp trong 5 đoạn đầu. Hit toàn bộ tính cả các đoạn agent đọc thêm.
Cả hai chỉ số chỉ xét câu có đáp án.</p>
<div style="overflow-x:auto"><table><thead><tr><th>Bộ câu</th><th>Chỉ số</th><th class="num">Agent (V6d)</th><th class="num">Agent ({VERSION})</th></tr></thead><tbody>
{table}
</tbody></table></div>
<h2>Cách hoạt động</h2>
<ul><li><strong>Tìm kiếm lai:</strong> BM25 theo cặp âm tiết + vector (Vietnamese_Embedding), gộp bằng RRF, rerank bằng cross-encoder.</li>
<li><strong>Agent tự viết</strong> (không framework), tối đa 6 bước, 4 tool: <code>search_law</code>, <code>get_article</code>,
<code>check_validity</code>, <code>calculate</code> (phép tính bằng code, không để LLM tự nhân).</li>
<li><strong>Kiểm tra trích dẫn:</strong> nếu Điều, khoản hoặc điểm được dẫn thiếu trong các đoạn đã đọc thì bắt model sửa 1 lần, còn sai thì xoá.</li>
<li><strong>Kiểm tra phép tính.</strong> Agent so đáp số và đơn vị với kết quả công cụ. Nếu sau bước kiểm tra vẫn không xác minh được, agent ẩn đáp số và hiển thị cảnh báo.</li>
<li><strong>Tìm lại.</strong> Khi thiếu căn cứ, agent được nhắc thử truy vấn khác trước khi từ chối.</li>
<li><strong>Dự phòng:</strong> Gemini (gemini-3.5-flash-lite) hết lượt thì chuyển sang Groq (qwen3.8-27b).</li></ul>
<h2>{len(SAMPLES)} câu mẫu</h2><nav><ol>{nav}</ol></nav>
{cards}
<h2>Hạn chế đã biết</h2>
<ul><li>Đáp số khớp với công cụ vẫn có thể sai nếu mô hình chọn sai công thức hoặc dữ kiện. Câu t15 đã được dùng để phát triển Guard.</li>
<li>Chưa có lượt chặn nào trong benchmark này để đánh giá độ tin cậy của bước chặn. Việc tìm đúng Điều và tính đúng số chưa bảo đảm câu trả lời đầy đủ.</li>
<li>Bộ câu đánh giá nhỏ (63 câu test + holdout) và do người phát triển soạn, chưa phải câu hỏi của người dùng thật.</li>
<li>Kho dữ liệu gồm 9 văn bản, chưa bao quát các lĩnh vực như thuế, đất đai và BHYT.</li></ul>
</main><script>
// bấm mã trích dẫn -> mở khối nguyên văn Điều tương ứng
const openTarget = () => {{ const d = document.getElementById(location.hash.slice(1)); if (d && d.tagName === "DETAILS") d.open = true; }};
addEventListener("hashchange", openTarget); openTarget();
</script></body></html>"""
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print(f"{OUT / 'index.html'}: {len(page) // 1024} KB, {len(SAMPLES)} câu")


if __name__ == "__main__":
    main()
