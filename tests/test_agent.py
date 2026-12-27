"""Vòng lặp agent với LLM và retriever giả: không tốn quota, không cần GPU. Chạy: python tests/test_agent.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import agent  # noqa: E402
import llm  # noqa: E402
import rag  # noqa: E402

REAL_CHAT = llm.chat  # _fake thay llm.chat, test gọi chat thật thì dùng bản này

CHUNK = {"chunk_id": "139264:98:k1", "doc_id": "139264", "so_ky_hieu": "45/2019/QH14", "dieu": 98, "khoan": [1],
         "dieu_title": "Tiền lương làm thêm giờ", "text": "1. Ngày thường, ít nhất bằng 150%;", "score": 2.0}


SEARCHES = []  # rerank_n của từng lượt search_law giả


def _tc(i, name, args):
    return {"id": i, "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


def _fake(replies, search_score=2.0):
    """Thay llm.chat bằng danh sách trả lời định sẵn; ghi lại provider và messages mỗi lượt."""
    seen = []

    def chat(messages, provider="gemini", model="m", **kw):
        seen.append((provider, kw.get("tool_choice"), messages))
        r = replies.pop(0)
        if isinstance(r, Exception):
            raise r
        msg = r if isinstance(r, dict) else {"role": "assistant", "content": r}
        return {"text": msg.get("content") or "", "message": msg, "usage": {"total_tokens": 10}, "seconds": 0.0}
    llm.chat = chat
    SEARCHES.clear()

    def search(q, k=5, rerank_n=20):
        SEARCHES.append(rerank_n)
        return [{**CHUNK, "score": search_score}]
    rag.search = search
    rag._expired = lambda: {}
    return seen


def test_calculate():
    assert agent.calculate("40000 * 1.5 * 10") == {"result": 600000, "formatted": "600.000"}
    assert agent.calculate("(12 + 2) / 4")["formatted"] == "3,5"
    for bad in ("__import__('os')", "2 ** 100", "abs(-1)", "6.000.000 * 2"):
        try:
            agent.calculate(bad)
            raise AssertionError(bad)
        except (ValueError, SyntaxError):
            pass


def test_get_article_joins_chunks():
    c = lambda k, t: {"doc_id": "1", "dieu": 5, "dieu_title": "T", "so_ky_hieu": "X", "chunk_id": f"1:5:{k}",
                      "text": f"Luật > Điều 5 > Khoản {k}\n{t}"}
    agent._articles.cache_clear()
    orig = rag._index
    rag._index = lambda: ([c("k1", "1. Mở đầu:\na) điểm a"), c("k1b", "1. Mở đầu:\nb) điểm b"),
                           c("k2", "2. Khoản hai:\na) điểm a")], None, None)
    try:
        cs, text = agent.get_article("1", 5)
        assert len(cs) == 3 and text.split("\n")[1:] == ["1. Mở đầu:", "a) điểm a", "b) điểm b",
                                                            "2. Khoản hai:", "a) điểm a"]  # dòng lặp hợp lệ giữ nguyên
    finally:
        rag._index = orig
        agent._articles.cache_clear()


def test_drop_invalid():
    assert agent._drop_invalid("A [1:2, 1:9] B [1:9].", ["1:9"]) == "A [1:2] B ."


def test_loop_tool_then_answer():
    seen = _fake([{"role": "assistant", "content": None, "tool_calls": [_tc("a", "calculate", {"expression": "40000*1.5*10"})]},
                  "Được 600.000 đồng [139264:98:1]."])
    r = agent.answer("Làm thêm 10 giờ ngày thường, lương giờ 40.000 thì được bao nhiêu?")
    assert r["answer"].startswith("Được 600.000") and r["citations"]["valid"] == ["139264:98:1"]
    tool_msg = [m for m in seen[1][2] if m["role"] == "tool"][0]  # messages là cùng 1 list, đã được nối thêm
    assert json.loads(tool_msg["content"])["result"] == 600000
    assert r["llm_calls"] == 2 and r["tool_calls"] == 2  # search ban đầu + calculate
    _fake(["Trả lời [139264:98]."])
    agent.answer("Hỏi gì đó?", rerank_n=0)
    assert SEARCHES == [0]  # cấu hình Space (không rerank) được truyền xuống retriever


def test_refuse_below_threshold_without_llm():
    seen = _fake([], search_score=-9.0)
    r = agent.answer("Thuế đất nông nghiệp tính thế nào?", hard_refuse=True)
    assert r["citations"]["refused"] and r["llm_calls"] == 0 and not seen


def test_refusal_needs_second_search():
    refuse = "Không tìm thấy căn cứ trong các văn bản được cung cấp."
    seen = _fake([refuse, {"role": "assistant", "content": None, "tool_calls": [_tc("s", "search_law", {"query": "thuật ngữ"})]},
                  refuse], search_score=-9.0)
    r = agent.answer("Thuế đất nông nghiệp tính thế nào?")
    assert r["citations"]["refused"] and len(seen) == 3  # từ chối -> bị yêu cầu tìm lại -> tìm -> từ chối hẳn
    assert any(m.get("content") == agent.NUDGE for m in seen[1][2])


def test_max_steps_and_bad_tool_args():
    loop = {"role": "assistant", "content": None, "tool_calls": [_tc("x", "calculate", {"expression": "2**8"})]}
    seen = _fake([loop] * (agent.MAX_STEPS - 1) + ["Không tìm thấy căn cứ trong các văn bản được cung cấp."])
    r = agent.answer("Câu hỏi lặp mãi?")
    assert len(seen) == agent.MAX_STEPS and seen[-1][1] == "none"  # lượt cuối cấm gọi tool
    assert [m for m in seen[1][2] if m["role"] == "tool"][0]["content"].startswith("Lỗi:")  # lỗi tool trả về cho model, không làm sập vòng lặp


def test_citation_repair_then_strip():
    _fake(["Sai [139264:99].", "Vẫn sai [139264:99] và đúng [139264:98]."])
    r = agent.answer("Hỏi gì đó?")
    assert r["answer"] == "Vẫn sai  và đúng [139264:98]." and r["warnings"] and not r["citations"]["invalid"]


def test_fallback_on_rate_limit():
    seen = _fake([llm.RateLimited("429"), "Trả lời [139264:98]."])
    r = agent.answer("Hỏi gì đó?")
    assert [s[0] for s in seen] == ["gemini", "groq"] and r["provider"] == llm.FALLBACK[1]


def test_daily_quota_fails_fast():
    import io, urllib.error, urllib.request
    calls = []

    def urlopen(req, timeout):
        calls.append(1)
        raise urllib.error.HTTPError(req.full_url, 429, "x", {}, io.BytesIO(b"Requests per day limit exceeded"))
    orig, key = urllib.request.urlopen, llm._key
    urllib.request.urlopen, llm._key = urlopen, lambda n: "k"
    try:
        REAL_CHAT([{"role": "user", "content": "x"}], "gemini", "m", retries=3)
        assert False
    except llm.RateLimited:
        assert len(calls) == 1  # không ngủ chờ thử lại khi đã hết quota ngày
    finally:
        urllib.request.urlopen, llm._key = orig, key


def test_network_drop_retries():
    import io, json as J, time, urllib.request
    from http.client import RemoteDisconnected
    calls = []

    def urlopen(req, timeout):
        calls.append(1)
        if len(calls) == 1:
            raise RemoteDisconnected("Remote end closed connection without response")
        return io.BytesIO(J.dumps({"choices": [{"message": {"content": "ok"}}]}).encode())
    orig, key, sleep = urllib.request.urlopen, llm._key, time.sleep
    urllib.request.urlopen, llm._key, time.sleep = urlopen, lambda n: "k", lambda s: None
    try:
        assert REAL_CHAT([{"role": "user", "content": "x"}], "gemini", "m", retries=3)["text"] == "ok"
        assert len(calls) == 2
    finally:
        urllib.request.urlopen, llm._key, time.sleep = orig, key, sleep

def test_for_provider_strips_gemini_fields():
    m = {"role": "assistant", "content": "x", "extra_content": {"google": {}}, "reasoning": "r",
         "tool_calls": [{**_tc("a", "calculate", {}), "extra_content": {"google": {"thought_signature": "s"}}}]}
    assert agent._for_provider("gemini", [m]) == [m]
    out = agent._for_provider("groq", [m])[0]
    assert set(out) == {"role", "content", "tool_calls"} and "extra_content" not in out["tool_calls"][0]


def test_session_memory():
    _fake(["A1 [139264:98]."])
    s = agent.Session(k=1)
    s.ask("Câu một?")
    seen = _fake(["Câu độc lập 2", "A2 [139264:98].", "TÓM TẮT 1"])
    s.ask("Câu hai?")
    assert "Câu một?" in seen[0][2][0]["content"]  # có lịch sử -> viết lại thành câu độc lập
    assert s.summary == "TÓM TẮT 1" and s.turns == [("Câu hai?", "A2 [139264:98].")]
    assert s.history()[0]["content"].endswith("TÓM TẮT 1")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)


def test_summary_failure_preserves_history_and_answer():
    s = agent.Session(k=1)
    s.turns = [("Q1", "A1")]
    s.summary = "old"
    _fake(["Câu hai?", "A2 [139264:98].", llm.RateLimited("429")])
    r = s.ask("Câu hai?")
    assert r["warnings"] and r["answer"].startswith("A2")
    assert s.summary == "old" and len(s.turns) == 2 and s.turns[0] == ("Q1", "A1")
    _fake(["Câu ba?", "A3 [139264:98].", "summary1", "summary2"])
    s.ask("Câu ba?")
    assert s.summary == "summary2" and len(s.turns) == 1


def test_guard_retries_missing_total():
    _fake(["Có 300%, 30% và 20% [139264:98].",
           {"role": "assistant", "tool_calls": [_tc("sum", "calculate", {"expression":"300+30+0.2*300"})]},
           "Đáp số: 390% [139264:98:1]."])
    r = agent.answer("Mức lương này bằng bao nhiêu so với ngày thường?")
    assert r["answer"].startswith("Đáp số: 390%")
    assert r["llm_calls"] == 3 and r["tool_calls"] == 2
    assert [s["name"] for s in r["trace"] if s["kind"] == "guard"] == ["calculation_retry"]


def test_guard_rejects_wrong_total_after_retry():
    seen = _fake([{"role": "assistant", "tool_calls": [_tc("a", "calculate", {"expression":"50000*8"})]},
                  "Đáp số: 300.000 đồng [139264:98].", "Đáp số: 400.000 ngày [139264:98]."])
    r = agent.answer("Lương giờ 50.000 đồng, làm 8 giờ được bao nhiêu?")
    assert len(seen) == 3 and r["warnings"] and r["citations"]["refused"]
    assert "400.000" not in r["answer"]


def test_guard_checks_repaired_answer():
    _fake([{"role": "assistant", "tool_calls": [_tc("a", "calculate", {"expression":"12+3"})]},
           "15 ngày [139264:99].", "Đáp số: 14 ngày [139264:98]."])
    r = agent.answer("Làm việc 15 năm thì được nghỉ phép năm bao nhiêu ngày?")
    assert r["citations"]["refused"] and r["warnings"]


def test_guard_skips_refusal_and_legacy_config():
    refusal = "Không tìm thấy căn cứ trong các văn bản được cung cấp."
    _fake([refusal, refusal])
    q = "Lương 10 triệu đồng phải đóng thuế bao nhiêu?"
    assert agent.answer(q)["llm_calls"] == 2
    _fake(["Cần thêm thông tin."])
    assert agent.answer(q, calculation_guard=False)["llm_calls"] == 1


def test_percent_formula_mismatch_triggers_retry():
    def calc(expression):
        return {"role": "assistant", "tool_calls": [_tc("c", "calculate", {"expression": expression})]}
    _fake([calc("200+25+10"), "200% + 25% + (10% × 200%) = 235% [139264:98].",
           calc("200+25+0.1*200"), "Đáp số: 245% [139264:98]."])
    r = agent.answer("Đơn giá này bằng bao nhiêu so với ngày thường?")
    assert r["answer"].startswith("Đáp số: 245%") and not r["warnings"]
    assert sum(s["name"] == "calculation_retry" for s in r["trace"]) == 1


def test_guard_rejects_literal():
    _fake([{"role": "assistant", "tool_calls": [_tc("x", "calculate", {"expression": "999"})]},
           "999% [139264:98].", "999% [139264:98]."])
    r = agent.answer("Mức lương bằng bao nhiêu so với ngày thường?")
    assert r["citations"]["refused"] and r["warnings"]


def test_guard_last_call_only():
    _fake([{"role": "assistant", "tool_calls": [_tc("a", "calculate", {"expression": "2*100"}),
                                               _tc("b", "calculate", {"expression": "2*120"})]},
           "200% [139264:98].", "200% [139264:98]."])
    assert agent.answer("Mức lương bằng bao nhiêu so với ngày thường?")["citations"]["refused"]
