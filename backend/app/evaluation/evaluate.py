"""python -m app.evaluation.evaluate [--retrieval-only]"""
import json, sys, time
from pathlib import Path
from ..services import llm_service, retriever
from ..services.vector_store import index_documents

def norm(s):
    return s.lower().replace(",", "")

def main(full):
    index_documents()
    cases = json.loads((Path(__file__).parent / "test_questions.json").read_text(encoding="utf-8"))
    stats, rows = {}, []
    add = lambda name, value: stats.setdefault(name, []).append(float(value))
    for c in cases:
        chunks = retriever.retrieve(c["question"])
        src, values = c["expected_source"], c["expected_values"]
        row = {"question": c["question"]}
        if src:
            ranks = [n for n, h in enumerate(chunks, 1) if h["metadata"]["source"] == src]
            add("hit_rate@k", bool(ranks))
            add("source_precision@k", len(ranks) / len(chunks) if chunks else 0)
            add("mrr", 1 / ranks[0] if ranks else 0)
            if values:
                ctx = norm(" ".join(h["text"] for h in chunks))
                add("value_recall@k", sum(norm(v) in ctx for v in values) / len(values))
        if full:
            text, sources, grounded = llm_service.answer(c["question"], chunks)
            row.update(answer=text, cited=[s["document"] for s in sources])
            if not src:
                add("abstention_accuracy", not grounded)
            else:
                add("answered_rate", grounded)
                add("citation_accuracy", any(s["document"] == src for s in sources))
                if values:
                    add("answer_has_expected_values", all(norm(v) in norm(text) for v in values))
            time.sleep(8)  # stay under free-tier rate limits
        rows.append(row)
    summary = {k: round(sum(v) / len(v), 3) for k, v in stats.items()}
    print(json.dumps(summary, indent=2))
    out = Path(__file__).parent / "results.json"
    out.write_text(json.dumps({"summary": summary, "cases": rows}, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    main("--retrieval-only" not in sys.argv)
