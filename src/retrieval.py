"""Retrieval: tách từ tiếng Việt, BM25 (ma trận thưa), dense embedding có cache.

Dùng chung cho đánh giá (tuần 2) và tool search_law của agent (tuần 3+).
"""
import re
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix

from vn_text import normalize

CACHE = Path(__file__).resolve().parent.parent / "data" / "cache"

# ---------- Tách từ ----------

_TOKEN = re.compile(r"\w+")

# Viết tắt hay gặp trong câu hỏi người dùng -> dạng đầy đủ như trong văn bản luật.
# Chỉ áp cho QUERY (văn bản luật ít viết tắt). Khoá viết thường, sau normalize.
# Không đưa các viết tắt trùng từ thường ("tư", "tt", "k") để tránh mở rộng nhầm.
ABBREVIATIONS = {
    "nlđ": "người lao động", "nsdlđ": "người sử dụng lao động", "hđlđ": "hợp đồng lao động",
    "bhxh": "bảo hiểm xã hội", "bhyt": "bảo hiểm y tế", "bhtn": "bảo hiểm thất nghiệp",
    "tnlđ": "tai nạn lao động", "bnn": "bệnh nghề nghiệp", "tưlđtt": "thỏa ước lao động tập thể",
    "cty": "công ty", "dn": "doanh nghiệp", "ko": "không", "kh": "không",
    "đc": "được", "dc": "được", "vs": "với", "lđ": "lao động", "tg": "thời gian",
    "qđ": "quyết định", "nđ": "nghị định", "blld": "bộ luật lao động", "blđ": "bộ luật lao động",
}


def syllables(text: str) -> list[str]:
    """Tách theo âm tiết (khoảng trắng), viết thường, bỏ dấu câu."""
    return _TOKEN.findall(normalize(text).lower())


def syllable_bigrams(text: str) -> list[str]:
    """Âm tiết + cặp âm tiết liền kề ("người_lao", "lao_động"): bắt được từ ghép mà không cần bộ tách từ."""
    s = syllables(text)
    return s + [f"{a}_{b}" for a, b in zip(s, s[1:])]


def words(text: str) -> list[str]:
    """Tách từ bằng underthesea (CRF): "người lao động" -> "người_lao_động"."""
    from underthesea import word_tokenize
    toks = word_tokenize(normalize(text).lower())
    return [t.replace(" ", "_") for t in toks if _TOKEN.search(t)]


def words_pyvi(text: str) -> list[str]:
    """Tách từ bằng pyvi: nhanh hơn underthesea ~8 lần (đo trên 300 điều Zalo: 46k vs 5,6k âm tiết/giây)."""
    from pyvi import ViTokenizer
    return [t for t in ViTokenizer.tokenize(normalize(text).lower()).split() if _TOKEN.search(t)]


def expand_abbreviations(text: str) -> str:
    return " ".join(ABBREVIATIONS.get(t, t) for t in syllables(text))


# ---------- BM25 ----------

class BM25:
    """Okapi BM25, tính sẵn trọng số từng (doc, term) vào ma trận thưa.

    score(q, d) = Σ_{t∈q} idf(t) · tf(t,d)·(k1+1) / (tf(t,d) + k1·(1 − b + b·|d|/avgdl))
    idf(t) = ln(1 + (N − df + 0.5)/(df + 0.5))   (dạng Lucene, luôn ≥ 0)
    Truy vấn = cộng các cột của ma trận -> 1 phép nhân thưa, nhanh cả với 61k doc.
    """

    def __init__(self, docs: list[list[str]], k1: float = 1.2, b: float = 0.75):
        self.vocab: dict[str, int] = {}
        rows, cols, tfs = [], [], []
        for i, toks in enumerate(docs):
            for t, c in Counter(toks).items():
                rows.append(i)
                cols.append(self.vocab.setdefault(t, len(self.vocab)))
                tfs.append(c)
        rows, cols, tfs = np.array(rows), np.array(cols), np.array(tfs, dtype=np.float32)
        n, v = len(docs), len(self.vocab)
        dl = np.array([len(d) for d in docs], dtype=np.float32)
        df = np.bincount(cols, minlength=v)
        idf = np.log(1 + (n - df + 0.5) / (df + 0.5)).astype(np.float32)
        w = idf[cols] * tfs * (k1 + 1) / (tfs + k1 * (1 - b + b * dl[rows] / dl.mean()))
        # CSR theo term (term x doc): lấy hàng theo term của query rất rẻ.
        self.W = csr_matrix((w, (cols, rows)), shape=(v, n))

    def scores(self, query: list[str]) -> np.ndarray:
        ids = [self.vocab[t] for t in query if t in self.vocab]  # lặp từ trong query -> đếm lặp, như BM25 chuẩn
        if not ids:
            return np.zeros(self.W.shape[1], dtype=np.float32)
        return np.asarray(self.W[ids].sum(axis=0)).ravel()


# ---------- Dense ----------

MODELS = {
    "bge-m3": ("BAAI/bge-m3", "5617a9f61b028005a4858fdac845db406aefb181"),
    "vn-emb": ("AITeamVN/Vietnamese_Embedding", "dea33aa1ab339f38d66ae0a40e6c40e0a9249568"),
}
_loaded: dict = {}


def _device(device: str | None) -> str:
    """Chọn thiết bị; nếu là GPU thì nhả model GPU cũ: 2 model fp16 trên GPU 4 GB tràn sang RAM hệ thống, chậm ~100 lần."""
    import torch
    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    if dev == "cuda":
        for k in [k for k in _loaded if k.endswith("@cuda")]:
            del _loaded[k]
        torch.cuda.empty_cache()
    return dev


def load_model(key: str, max_len: int = 512, device: str | None = None):
    """fp16 trên GPU nếu có. Cả hai model không cần prefix query, không cần tách từ.
    device="cpu": giữ model ở CPU (app: mã hoá 1 câu hỏi ~0,1 s, nhường GPU cho reranker)."""
    import torch
    for k in _loaded:
        if k.startswith(key + "@") and (device is None or k == f"{key}@{device}"):
            return _loaded[k]
    from sentence_transformers import SentenceTransformer
    name, rev = MODELS[key]
    dev = _device(device)
    m = SentenceTransformer(name, revision=rev, device=dev,
                            model_kwargs={"torch_dtype": torch.float16} if dev == "cuda" else {})
    m.max_seq_length = max_len
    _loaded[f"{key}@{dev}"] = m
    return m


def encode(key: str, texts: list[str], cache_name: str | None = None, max_len: int = 512, device: str | None = None,
           batch_size: int = 2) -> np.ndarray:
    """Vector chuẩn hoá L2 (float16 khi lưu). Có cache_name -> lưu/đọc data/cache/{cache_name}.npy.

    ponytail: batch_size=2 vì GPU 4 GB dùng chung với desktop (VRAM trống ~0). Batch 16 làm
    Windows đẩy bộ nhớ sang RAM hệ thống: đo được 2,1 doc/s so với 26,5 doc/s ở batch 2.
    GPU có VRAM trống thì tăng lên 32–64.
    """
    path = CACHE / f"{cache_name}.npy" if cache_name else None
    if path and path.exists():
        emb = np.load(path)
        if len(emb) == len(texts):
            return emb
    model = load_model(key, max_len, device)
    if not path:  # query: không cache
        return model.encode(texts, batch_size=batch_size, normalize_embeddings=True).astype(np.float16)
    # Corpus: embed theo khối, lưu checkpoint từng khối, giải phóng VRAM sau mỗi khối.
    # Lần chạy liền mạch đầu tiên bị chậm dần (>4,5 giờ chưa xong 61k điều), nghi do bộ nhớ đệm
    # allocator phình ra, tràn VRAM sang RAM hệ thống.
    import time, torch
    parts_dir = CACHE / f"{cache_name}.parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    step, parts, t0 = 2000, [], time.perf_counter()
    for i in range(0, len(texts), step):
        part = parts_dir / f"{i:06d}.npy"
        if not part.exists():
            np.save(part, model.encode(texts[i:i + step], batch_size=batch_size,
                                       normalize_embeddings=True).astype(np.float16))
            torch.cuda.empty_cache()
            done = min(i + step, len(texts))
            print(f"  {cache_name}: {done}/{len(texts)} ({time.perf_counter() - t0:.0f}s)", flush=True)
        parts.append(np.load(part))
    emb = np.concatenate(parts)
    np.save(path, emb)
    for p in parts_dir.iterdir():
        p.unlink()
    parts_dir.rmdir()
    return emb


# ---------- Hybrid & rerank ----------

RRF_K = 60  # hằng số chuẩn của Reciprocal Rank Fusion (Cormack et al., 2009)
RERANKER = ("AITeamVN/Vietnamese_Reranker", "f536976248403314225d7fdfdbc87f0e9516a54e")


def rrf(rankings: list[np.ndarray], n: int) -> np.ndarray:
    """Điểm RRF trên n tài liệu: tổng 1/(RRF_K + hạng) qua các danh sách xếp hạng (mảng chỉ số)."""
    s = np.zeros(n)
    for idx in rankings:
        s[idx] += 1 / (RRF_K + np.arange(1, len(idx) + 1))
    return s


def rerank(query: str, passages: list[str], max_len: int = 512, batch_size: int = 4) -> np.ndarray:
    """Điểm cross-encoder (logit) cho từng cặp (query, passage). Cắt passage ở max_len token."""
    import torch
    if not any(k.startswith("reranker@") for k in _loaded):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        dev = _device(None)
        name, rev = RERANKER
        m = AutoModelForSequenceClassification.from_pretrained(
            name, revision=rev, dtype=torch.float16 if dev == "cuda" else torch.float32).to(dev).eval()
        # Repo reranker chỉ có sentencepiece.bpe.model, transformers 5 đọc nhầm thành file tiktoken.
        # Dùng tokenizer XLM-R của Vietnamese_Embedding: đã kiểm tra ra token giống hệt trên 300 chunk.
        _loaded[f"reranker@{dev}"] = (AutoTokenizer.from_pretrained(MODELS["vn-emb"][0], revision=MODELS["vn-emb"][1]), m)
    tok, m = next(v for k, v in _loaded.items() if k.startswith("reranker@"))
    out = []
    with torch.inference_mode():
        for i in range(0, len(passages), batch_size):
            x = tok([[query, p] for p in passages[i:i + batch_size]], padding=True, truncation="only_second",
                    max_length=max_len, return_tensors="pt").to(m.device)
            out.append(m(**x).logits.view(-1).float().cpu().numpy())
    return np.concatenate(out)


def top_k(scores: np.ndarray, k: int) -> np.ndarray:
    """Chỉ số k điểm cao nhất, giảm dần (argpartition: O(n) thay vì sort cả mảng)."""
    k = min(k, len(scores))
    idx = np.argpartition(-scores, k - 1)[:k]
    return idx[np.argsort(-scores[idx])]
