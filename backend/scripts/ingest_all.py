"""Load reports -> chunk -> embed -> store in ChromaDB.

Usage:
  python -m scripts.ingest_all                 # all reports
  python -m scripts.ingest_all infosys_fy25    # one report
"""
import sys
import time

from app.config import EMBED_BATCH_SIZE, EMBED_TOKENS_PER_MINUTE, REPORTS_DIR
from app.ingest import chunk_pages, load_all_reports, load_pdf
from app.llm import embed_texts
from app.store import get_collection


def main():
    if len(sys.argv) == 2:
        pages = load_pdf(REPORTS_DIR / f"{sys.argv[1]}.pdf")
    else:
        pages = load_all_reports()

    chunks = chunk_pages(pages)
    collection = get_collection()
    print(f"{len(chunks)} chunks to process. Already in store: {collection.count()}")

    for start in range(0, len(chunks), EMBED_BATCH_SIZE):
        batch = chunks[start:start + EMBED_BATCH_SIZE]
        ids = [c["id"] for c in batch]

        # Skip batches that are already stored (lets you resume after a stop)
        already = collection.get(ids=ids)["ids"]
        if len(already) == len(ids):
            continue

        vectors = embed_texts([c["text"] for c in batch], "RETRIEVAL_DOCUMENT")
        collection.upsert(
            ids=ids,
            documents=[c["text"] for c in batch],
            embeddings=vectors,
            metadatas=[c["metadata"] for c in batch],
        )
        done = min(start + EMBED_BATCH_SIZE, len(chunks))
        print(f"  stored {done}/{len(chunks)}")
        # Pace requests to stay under the per-minute token limit
        est_tokens = sum(len(c["text"]) for c in batch) // 4
        time.sleep(60 * est_tokens / EMBED_TOKENS_PER_MINUTE)
    print(f"Done. Chunks in store: {collection.count()}")


if __name__ == "__main__":
    main()