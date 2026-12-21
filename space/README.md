---
title: Tro ly luat lao dong
emoji: ⚖️
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 6.34.0
python_version: "3.11"
app_file: app.py
pinned: false
---

Trợ lý tra cứu pháp luật lao động Việt Nam có trích dẫn điều khoản (agentic RAG).
Thông tin tham khảo, không thay thế tư vấn pháp lý. Câu hỏi được gửi tới API Google Gemini (dự phòng: Groq) để sinh câu trả lời.

Cần đặt trong Settings > Variables and secrets: `GEMINI_API_KEY`, `GROQ_API_KEY`.
