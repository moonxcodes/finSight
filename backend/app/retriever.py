"""Find the chunks most relevant to a question."""
from app.config import TOP_K
from app.llm import embed_texts
from app.store import get_collection


def retrieve(question: str, doc_ids: list[str] | None = None, k: int = TOP_K) -> list[dict]:
    """Return the k closest chunks, keeping only the best chunk from each page."""
    query_vector = embed_texts([question], "RETRIEVAL_QUERY")[0]
    where = {"doc_id": {"$in": doc_ids}} if doc_ids else None

    res = get_collection().query(query_embeddings=[query_vector], n_results=k * 3, where=where)

    chunks, seen_pages = [], set()
    for meta, doc, dist in zip(res["metadatas"][0], res["documents"][0], res["distances"][0]):
        key = (meta["doc_id"], meta["page"])
        if key in seen_pages:
            continue  # already have a better chunk from this page
        seen_pages.add(key)
        chunks.append({"doc_id": meta["doc_id"], "page": meta["page"], "text": doc, "distance": dist})
        if len(chunks) == k:
            break
    return chunks