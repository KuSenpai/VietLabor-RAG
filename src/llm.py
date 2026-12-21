"""Gọi LLM qua endpoint tương thích OpenAI (Gemini, Groq) bằng urllib, không cần SDK.

Key đọc từ .env ở thư mục gốc (GEMINI_API_KEY, GROQ_API_KEY). Đổi provider = đổi URL + model.
Tên model và giới hạn đã kiểm tra trực tiếp ngày 17/12/2026 (xem reports/week3.md).
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROVIDERS = {
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "GEMINI_API_KEY"),
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY"),
}
GEN = ("gemini", "gemini-3.5-flash-lite")  # sinh câu trả lời
JUDGE = ("groq", "openai/gpt-oss-120b")    # chấm: khác provider với GEN để tránh tự chấm
FALLBACK = ("groq", "qwen/qwen3.8-27b")    # agent chuyển sang khi Gemini 429; khác model judge


def _key(name: str) -> str:
    if name not in os.environ and (ROOT / ".env").exists():
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            if k.strip() and v.strip():
                os.environ.setdefault(k.strip(), v.strip().strip('"'))
    return os.environ[name]


class RateLimited(RuntimeError):
    """Hết lượt thử mà vẫn 429 (hết quota) hoặc 503 (quá tải): người gọi có thể đổi provider."""


def chat(messages: list[dict], provider: str = GEN[0], model: str = GEN[1], temperature: float = 0.0,
         json_mode: bool = False, retries: int = 5, tools: list | None = None, tool_choice: str | None = None) -> dict:
    """-> {"text", "message", "usage", "seconds"}. Thử lại khi 429/5xx (Gemini hay trả 503 lúc quá tải).

    "message" là nguyên message của model (kể cả tool_calls); agent gửi lại nguyên văn ở lượt sau,
    vì Gemini 3 kèm thought_signature trong tool call và đòi nhận lại.
    """
    url, key_name = PROVIDERS[provider]
    body = {"model": model, "messages": messages, "temperature": temperature}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    if tools:
        body["tools"] = tools
    if tool_choice:
        body["tool_choice"] = tool_choice
    req = urllib.request.Request(url, json.dumps(body).encode(), {
        "Authorization": "Bearer " + _key(key_name), "Content-Type": "application/json",
        "User-Agent": "python-client"})  # Groq (Cloudflare) chặn User-Agent mặc định của urllib
    for attempt in range(retries):
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
            msg = d["choices"][0]["message"]
            text = (msg.get("content") or "").replace("\u202f", " ")
            return {"text": text.strip(), "message": msg, "usage": d.get("usage", {}),
                    "seconds": time.perf_counter() - t0}
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            # Hết quota theo ngày (Gemini free: 500 request/ngày) thì thử lại vô ích -> báo ngay để agent đổi provider
            if e.code in (429, 503) and (attempt == retries - 1 or "per day" in body.lower()):
                raise RateLimited(f"{provider}/{model} HTTP {e.code}") from None
            if e.code not in (429, 500, 502, 503) or attempt == retries - 1:
                raise RuntimeError(f"{provider}/{model} HTTP {e.code}: {body[:300]}") from None
            wait = float(e.headers.get("retry-after") or 0) or 5 * 2 ** attempt
            print(f"  [{provider}] HTTP {e.code}, thử lại sau {wait:.0f}s")
            time.sleep(wait)
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:  # mạng rớt giữa chừng (gặp ở eval tuần 7)
            if attempt == retries - 1:
                raise
            print(f"  [{provider}] lỗi mạng {type(e).__name__}, thử lại sau {5 * 2 ** attempt}s")
            time.sleep(5 * 2 ** attempt)
    raise AssertionError("unreachable")


if __name__ == "__main__":
    for p, m in (GEN, JUDGE):
        r = chat([{"role": "user", "content": "Thủ đô Việt Nam là gì? Trả lời 1 từ."}], p, m)
        print(p, m, f"{r['seconds']:.1f}s", r["text"])
