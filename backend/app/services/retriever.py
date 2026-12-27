"""Hybrid retrieval: vector search + BM25, results interleaved."""
import re
from functools import lru_cache
from itertools import zip_longest
from rank_bm25 import BM25Okapi
from .. import config
from .embeddings import embed
from .vector_store import collection

def _tokens(text):
    return [t[:-1] if len(t) > 3 and t.endswith("s") else t
            for t in re.findall(r"[a-z0-9₹%]+", text.lower())]

@lru_cache(maxsize=1)
def _corpus():
    col = collection()
    data = col.get(include=["documents", "metadatas"])
    if not data["ids"]:
        raise RuntimeError("Knowledge base is empty. Run: python -m app.services.vector_store")
    rows = {i: {"text": d, "metadata": m} for i, d, m in zip(data["ids"], data["documents"], data["metadatas"])}
    return col, rows, list(rows), BM25Okapi([_tokens(rows[i]["text"]) for i in rows])

ABBREVIATIONS = {"fd": "fixed deposit", "rd": "recurring deposit", "emi": "equated monthly instalment"}

def expand(question):
    return re.sub(r"(?i)\b(fd|rd|emi)\b", lambda m: f"{m[0]} ({ABBREVIATIONS[m[0].lower()]})", question)

def retrieve(question: str, k: int | None = None):
    question = expand(question)
    k = k or config.TOP_K
    col, rows, ids, bm25 = _corpus()
    hits = col.query(query_embeddings=embed([question]), n_results=min(150, len(ids)))
    similarity = {i: 1 - d for i, d in zip(hits["ids"][0], hits["distances"][0])}
    if max(similarity.values()) < config.MIN_SIMILARITY:
        return []
    scores = bm25.get_scores(_tokens(question))
    keyword = [ids[n] for n in sorted(range(len(ids)), key=lambda n: -scores[n])[:150] if scores[n] > 0]
    # take turns between keyword and vector results, so neither can crowd the other out
    ordered = dict.fromkeys(i for pair in zip_longest(keyword, hits["ids"][0]) for i in pair if i)
    # the PDFs repeat FAQ answers: keep one copy of each and at most two FAQs
    best, seen, faqs = [], set(), 0
    for i in ordered:
        key = re.sub(r"Q\d{3}|case \d+|\[Reference[^\]]*\]|\W", "", rows[i]["text"])
        is_faq = "FAQ" in rows[i]["metadata"]["section"]
        if key not in seen and not (is_faq and faqs >= 2):
            seen.add(key)
            faqs += is_faq
            best.append(i)
        if len(best) == k:
            break
    return [{**rows[i], "score": round(similarity.get(i, 0.0), 3)} for i in best]
