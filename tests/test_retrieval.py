"""Chạy: python tests/test_retrieval.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import numpy as np  # noqa: E402
import retrieval as R  # noqa: E402
from retrieval import BM25, expand_abbreviations, syllable_bigrams, syllables, top_k  # noqa: E402


def test_bm25_matches_formula():
    docs = [["trợ", "cấp", "thôi", "việc"], ["thôi", "việc", "thôi", "việc", "ngay"], ["lương", "tối", "thiểu"]]
    k1, b = 1.2, 0.75
    s = BM25(docs, k1, b).scores(["thôi", "việc"])
    n, avgdl = 3, np.mean([len(d) for d in docs])

    def manual(d):
        total = 0.0
        for t in ["thôi", "việc"]:
            df = sum(t in x for x in docs)
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            tf = d.count(t)
            total += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(d) / avgdl))
        return total

    assert np.allclose(s, [manual(d) for d in docs], atol=1e-5), s
    assert s[2] == 0 and list(top_k(s, 2)) == [1, 0]
    assert not BM25(docs).scores(["không_có"]).any()


def test_tokenizers():
    assert syllables("Hoà giải, Điều 35.") == ["hòa", "giải", "điều", "35"]
    assert syllable_bigrams("người lao động") == ["người", "lao", "động", "người_lao", "lao_động"]
    assert expand_abbreviations("NLĐ nghỉ việc ko báo trước") == "người lao động nghỉ việc không báo trước"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)


def test_rrf():
    # Tài liệu 2 đứng đầu cả hai danh sách -> đầu bảng; 0 chỉ có ở một danh sách -> sau 1.
    s = R.rrf([np.array([2, 1, 0]), np.array([2, 1])], 4)
    assert list(np.argsort(-s)[:3]) == [2, 1, 0] and s[3] == 0
