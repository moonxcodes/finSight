"""The full RAG pipeline: question -> retrieved chunks -> grounded answer with citations."""
import re

from app.llm import NOT_FOUND, generate_answer
from app.retriever import retrieve


def answer_question(question: str, doc_ids: list[str] | None = None) -> dict:
    chunks = retrieve(question, doc_ids)
    answer = generate_answer(question, chunks)
    retrieved_pages = [c["page"] for c in chunks]

    if NOT_FOUND.lower() in answer.lower():
        return {"answer": NOT_FOUND, "citations": [], "retrieved_pages": retrieved_pages}

    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})
    citations = [
        {"doc_id": chunks[n - 1]["doc_id"], "page": chunks[n - 1]["page"],
         "snippet": chunks[n - 1]["text"][:300]}
        for n in cited if 1 <= n <= len(chunks)
    ]
    return {"answer": answer, "citations": citations, "retrieved_pages": retrieved_pages}