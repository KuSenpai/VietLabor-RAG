"""Giao diện Gradio cho agent tra cứu luật lao động (V6d).

Chạy local:  python app.py      (mở http://127.0.0.1:7860)
Trên HF Spaces: file này là entry point; key đặt trong Settings > Secrets (GEMINI_API_KEY, GROQ_API_KEY).
"""
import html
import os
import sys
from pathlib import Path

import gradio as gr
import torch

if not torch.cuda.is_available():  # HF Space CPU Basic: rerank top-20 mất ~37 s/lượt tìm -> tắt (reports/week5.md)
    os.environ.setdefault("RERANK_N", "0")

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import agent  # noqa: E402
import rag  # noqa: E402

DISCLAIMER = ("Thông tin tham khảo, không thay thế tư vấn pháp lý. Corpus gồm 9 văn bản luật lao động, "
              "BHXH, việc làm, xử phạt; cập nhật đến 21/12/2026. Câu hỏi được gửi tới API Google Gemini "
              "(dự phòng: Groq) để sinh câu trả lời: đừng nhập thông tin cá nhân.")
EXAMPLES = ["Công ty bắt tôi đặt cọc 5 triệu mới cho vào làm, vậy có đúng luật không?",
            "Lương giờ 40.000 đồng, tôi làm thêm 10 giờ ngày thường thì được trả ít nhất bao nhiêu?",
            "Công ty tôi ở vùng I, lương đóng BHTN bình quân 50 triệu. Mỗi tháng tôi được trợ cấp thất nghiệp bao nhiêu?",
            "nghi phep nam duoc may ngay neu lam o cty 11 nam"]


def sources(result: dict) -> str:
    """Mỗi Điều được trích -> 1 khối <details> bấm để mở nguyên văn cả Điều."""
    arts = dict.fromkeys(tuple(v.split(":")[:2]) for v in result["citations"]["valid"])
    blocks = []
    for doc, dieu in arts:
        r = agent.get_article(doc, int(dieu))
        if r:
            head, _, body = r[1].partition("\n")
            blocks.append(f"<details><summary>{html.escape(head)}</summary>\n\n{html.escape(body)}\n\n</details>")
    return "\n\n**Căn cứ** (bấm để xem nguyên văn):\n\n" + "\n".join(blocks) if blocks else ""


def trace_rows(result: dict) -> list[list]:
    return [[s["step"], s["kind"], s["name"], str(s["input"])[:120], s["output"][:200], s["seconds"]] for s in result["trace"]]


def respond(message: str, chat: list, session):
    session = session or agent.Session()  # memory riêng cho từng người dùng (gr.State)
    chat = chat + [{"role": "user", "content": message}]
    try:
        r = session.ask(message)
    except Exception as e:  # hết quota cả hai provider, mạng lỗi...: báo lỗi thay vì treo giao diện
        chat.append({"role": "assistant", "content": f"Lỗi khi gọi mô hình: {e}. Vui lòng thử lại sau."})
        return "", chat, session, [], ""
    chat.append({"role": "assistant", "content": r["answer"] + sources(r)})
    stats = (f"{r['seconds']['total']:.1f} giây · {r['llm_calls']} lượt gọi LLM · {r['tool_calls']} lượt gọi tool · "
             f"{r['tokens']} token · model {r['provider']}")
    notes = "\n".join(f"- ⚠️ {w}" for w in r["warnings"])
    return "", chat, session, trace_rows(r), stats + ("\n\n" + notes if notes else "")


with gr.Blocks(title="VietLabor-RAG — Trợ lý luật lao động") as demo:
    gr.Markdown(f"## VietLabor-RAG — Trợ lý tra cứu luật lao động có trích dẫn\n{DISCLAIMER}")
    session = gr.State(None)
    with gr.Row():
        with gr.Column(scale=3):
            chat = gr.Chatbot(height=560, label="Hỏi đáp")
            box = gr.Textbox(placeholder="Nhập câu hỏi về lao động, BHXH, trợ cấp…", show_label=False)
            gr.Examples(EXAMPLES, inputs=box)
            clear = gr.Button("Cuộc hội thoại mới")
        with gr.Column(scale=2):
            gr.Markdown("### Agent đã làm gì")
            stats = gr.Markdown()
            trace = gr.Dataframe(headers=["#", "loại", "tên", "input", "output", "giây"], wrap=True,
                                 label="Từng bước (tool, LLM, guard)")
    box.submit(respond, [box, chat, session], [box, chat, session, trace, stats])
    clear.click(lambda: ([], None, [], ""), None, [chat, session, trace, stats])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # log tiếng Việt khi chạy trên console Windows
    rag.search("khởi động", rerank_n=agent.RERANK_N)  # nạp index + model trước khi nhận câu hỏi đầu tiên (cold start)
    demo.launch()
