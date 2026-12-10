"""Read annual report PDFs into clean, page-numbered text."""
import re
import sys
from pathlib import Path

import pymupdf

REPORTS_DIR = Path(__file__).resolve().parent.parent / "data" / "reports"
MIN_CHARS = 200  # pages with less text than this are covers, photos or blank

def clean_text(text: str) -> str:
    """Tidy up whitespace from PDF extraction."""
    text = text.replace("\u00a0", " ")        # non-breaking spaces -> normal spaces
    text = re.sub(r"[ \t]+", " ", text)        # many spaces or tabs -> one space
    text = re.sub(r"\n\s*\n+", "\n\n", text)   # many blank lines -> one blank line
    return text.strip()                        # remove spaces at the start and end

def load_pdf(path: Path) -> list[dict]:
    """Return one dict per page that has real text: doc_id, page, text."""
    doc_id = path.stem  # "infosys_fy25.pdf" -> "infosys_fy25"
    pages = []
    with pymupdf.open(path) as doc:
        total = len(doc)
        for page_number, page in enumerate(doc, start=1):
            text = clean_text(page.get_text())
            if len(text) < MIN_CHARS:
                continue  # skip covers, photos and blank pages
            pages.append({"doc_id": doc_id, "page": page_number, "text": text})
    print(f"{path.name}: {total} pages, {len(pages)} kept with text")
    return pages

def load_all_reports(folder: Path = REPORTS_DIR) -> list[dict]:
    """Load every PDF in the reports folder."""
    all_pages = []
    for pdf_path in sorted(folder.glob("*.pdf")):
        all_pages.extend(load_pdf(pdf_path))
    print(f"Total: {len(all_pages)} pages across all reports")
    return all_pages

def find_pages(pages: list[dict], phrase: str) -> list[tuple[str, int]]:
    """Return (doc_id, page) for every page that contains the phrase."""
    phrase = phrase.lower()
    return [(p["doc_id"], p["page"]) for p in pages if phrase in p["text"].lower()]


def show_page(pages: list[dict], doc_id: str, page: int) -> None:
    """Print the start of one page so you can check it reads cleanly."""
    for p in pages:
        if p["doc_id"] == doc_id and p["page"] == page:
            print(f"\n--- {doc_id}, page {page} ---\n{p['text'][:1500]}")
            return
    print(f"Page {page} of {doc_id} was skipped or doesn't exist.")

if __name__ == "__main__":
    pages = load_all_reports()

    # Usage: python -m app.ingest infosys_fy25 50
    if len(sys.argv) == 3:
        show_page(pages, sys.argv[1], int(sys.argv[2]))
    else:
        show_page(pages, pages[0]["doc_id"], 50)