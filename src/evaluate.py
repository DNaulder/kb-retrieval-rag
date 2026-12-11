import csv
import sys
from pathlib import Path

from chunker import chunk_all
from loader import load_articles
from search import VISIBLE, KeywordIndex

EVAL_DIR = Path(__file__).resolve().parent.parent / "eval"


def ranked_docs(results, n=3):
    return list(dict.fromkeys(r["doc_id"] for r in results))[:n]


def evaluate(index, rows):
    hit1 = hit3 = scored = 0
    rr_total = 0.0
    forbidden_ok = forbidden_total = leaks = 0
    misses = []
    ranked_lower = []

    for row in rows:
        results = index.search(row["question"], row["role"], k=5)
        docs = ranked_docs(results)
        leaks += sum(1 for r in results if r["audience"] not in VISIBLE[row["role"]])

        if row["expected_doc"]:
            scored += 1
            if docs[:1] == [row["expected_doc"]]:
                hit1 += 1
            elif row["expected_doc"] in docs:
                ranked_lower.append((row["question"], row["expected_doc"], docs))
            if row["expected_doc"] in docs:
                hit3 += 1
                rr_total += 1 / (docs.index(row["expected_doc"]) + 1)
            else:
                misses.append((row["question"], row["expected_doc"], docs))

        if row["forbidden_doc"]:
            forbidden_total += 1
            if row["forbidden_doc"] not in docs:
                forbidden_ok += 1
            else:
                misses.append((row["question"], "must not return " + row["forbidden_doc"], docs))

    summary = {
        "questions scored": scored,
        "hit@1": f"{hit1}/{scored} ({hit1 / scored:.3f})",
        "hit@3": f"{hit3}/{scored} ({hit3 / scored:.3f})",
        "MRR": round(rr_total / scored, 3),
        "restricted docs correctly absent": f"{forbidden_ok}/{forbidden_total}",
        "restricted chunks returned": leaks,
    }
    return summary, misses, ranked_lower


if __name__ == "__main__":
    filename = "questions_heldout.csv" if "--heldout" in sys.argv else "questions.csv"
    path = EVAL_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Question file not found: {path}")
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Question file: {filename} ({len(rows)} rows)")

    chunks = chunk_all(load_articles())
    indexes = {"keyword (TF-IDF)": KeywordIndex(chunks)}
    if "--embeddings" in sys.argv:
        from embed_search import EmbeddingIndex, load_model_embedder

        indexes["embeddings (MiniLM)"] = EmbeddingIndex(chunks, load_model_embedder())

    for name, index in indexes.items():
        summary, misses, ranked_lower = evaluate(index, rows)
        print(f"\n=== {name} ===")
        for key, value in summary.items():
            print(f"{key}: {value}")
        print("Misses:")
        for question, expected, got in misses:
            print(f"  {question!r}\n    expected {expected}, got {got}")
        print("Found but not first:")
        for question, expected, got in ranked_lower:
            print(f"  {question!r}\n    expected {expected}, got {got}")