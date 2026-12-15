"""Score FinSight on eval/questions.json.

Usage: python -m scripts.run_eval baseline
       (the word after run_eval names this run; results go to eval/results_<name>.json)
"""
import json
import sys
import time
from datetime import datetime

from app.config import BACKEND_DIR
from app.rag import answer

EVAL_DIR = BACKEND_DIR / "eval"


def norm(text: str) -> str:
    """Lowercase and drop commas and spaces, so '26,750' matches '26750'."""
    return text.replace(",", "").replace(" ", "").lower()


def pct(part: int, whole: int) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "run"
    questions = json.loads((EVAL_DIR / "questions.json").read_text(encoding="utf-8"))
    results = []

    for q in questions:
        start = time.perf_counter()
        try:
            r = answer(q["question"], q["doc_ids"])
        except Exception as e:
            print(f"{q['id']:>2} ERROR  {type(e).__name__}: {str(e)[:120]}")
            r = {"answer": f"ERROR: {e}", "citations": [], "retrieved_pages": []}
        seconds = round(time.perf_counter() - start, 1)

        if q["type"] == "not_found":
            correct = r["citations"] == [] and "couldn't find" in r["answer"].lower()
            citation_ok = retrieval_ok = None
        else:
            correct = any(norm(e) in norm(r["answer"]) for e in q["expected"])
            cited_pages = {c["page"] for c in r["citations"]}
            citation_ok = bool(cited_pages & set(q["pages"]))
            retrieval_ok = bool(set(r["retrieved_pages"]) & set(q["pages"]))

        results.append({**q, "answer": r["answer"], "cited_pages": [c["page"] for c in r["citations"]],
                        "retrieved_pages": r["retrieved_pages"], "tools_used": r.get("tools_used", []),
                        "correct": correct, "citation_ok": citation_ok,
                        "retrieval_ok": retrieval_ok, "seconds": seconds})

        print(f"{q['id']:>2} {'PASS' if correct else 'FAIL'}  {seconds:>5}s  {q['question'][:50]}  "
              f"tools={r.get('tools_used', [])}")
        if not correct:
            print(f"        answer: {r['answer'][:160]}")
            print(f"        retrieved pages: {r['retrieved_pages']}")
        time.sleep(4)  # stay well under the per-minute limits

    answerable = [x for x in results if x["type"] != "not_found"]
    refusals = [x for x in results if x["type"] == "not_found"]
    summary = {
        "label": label,
        "date": datetime.now().isoformat(timespec="minutes"),
        "answer_accuracy_%": pct(sum(x["correct"] for x in answerable), len(answerable)),
        "citation_accuracy_%": pct(sum(x["citation_ok"] for x in answerable), len(answerable)),
        "retrieval_hit_rate_%": pct(sum(x["retrieval_ok"] for x in answerable), len(answerable)),
        "refusal_accuracy_%": pct(sum(x["correct"] for x in refusals), len(refusals)),
        "avg_seconds": round(sum(x["seconds"] for x in results) / len(results), 1),
    }
    print("\n=== SUMMARY ===")
    for key, value in summary.items():
        print(f"{key:>22}: {value}")

    out = EVAL_DIR / f"results_{label}.json"
    out.write_text(json.dumps({"summary": summary, "results": results}, indent=2, ensure_ascii=False),
                   encoding="utf-8")
    print(f"\nSaved to {out}")


if __name__ == "__main__":
    main()