"""Rank pages by how much they look like a P&L or a balance sheet."""
from app.ingest import load_all_reports


def flat(text: str) -> str:
    return " ".join(text.lower().split())


# Words a real statement page contains. Each one found adds 1 point.
BALANCE_SHEET_WORDS = [
    "balance sheet", "as at", "total assets", "equity and liabilities",
    "capital and liabilities", "total equity", "non-current assets",
    "current liabilities", "deposits", "advances", "reserves and surplus",
]
PROFIT_LOSS_WORDS = [
    "profit and loss", "for the year ended", "profit for the year",
    "total income", "total expenses", "tax expense", "earnings per",
    "revenue from operations", "interest earned", "interest expended",
    "operating expenses", "provisions and contingencies",
]


def score(t: str, words: list[str]) -> int:
    return sum(1 for w in words if w in t)


def profit_lines(text: str) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for i, line in enumerate(lines):
        if "profit for the year" in line.lower():
            return lines[i:i + 3]
    return []


pages = load_all_reports()
reports = sorted({p["doc_id"] for p in pages})

for doc_id in reports:
    doc_pages = [p for p in pages
                 if p["doc_id"] == doc_id and "consolidated" in flat(p["text"])]
    print(f"\n===== {doc_id} =====")
    for label, words in [("BALANCE SHEET", BALANCE_SHEET_WORDS),
                         ("P&L", PROFIT_LOSS_WORDS)]:
        ranked = sorted(doc_pages, key=lambda p: score(flat(p["text"]), words),
                        reverse=True)[:3]
        print(f"  Top {label} pages:")
        for p in ranked:
            s = score(flat(p["text"]), words)
            start = flat(p["text"])[:90]
            print(f"    page {p['page']:4}  score {s:2}  | {start}")
            if label == "P&L":
                print(f"               profit lines -> {profit_lines(p['text'])}")