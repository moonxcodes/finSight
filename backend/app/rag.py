"""The full RAG pipeline: question -> retrieved chunks -> grounded answer with citations."""
import re

from app.llm import NOT_FOUND, generate_answer
from app.retriever import retrieve

from app.snippets import make_snippet


def answer_question(question: str, doc_ids: list[str] | None = None) -> dict:
    chunks = retrieve(question, doc_ids)
    answer = generate_answer(question, chunks)
    retrieved_pages = [c["page"] for c in chunks]

    if NOT_FOUND.lower() in answer.lower():
        return {"answer": NOT_FOUND, "citations": [], "retrieved_pages": retrieved_pages}

    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})
    citations = [
        {"doc_id": chunks[n - 1]["doc_id"], "page": chunks[n - 1]["page"],
         "snippet": make_snippet(chunks[n - 1]["text"], answer), "ref": n}        for n in cited if 1 <= n <= len(chunks)
    ]
    return {"answer": answer, "citations": citations, "retrieved_pages": retrieved_pages}

def answer(question: str, doc_ids: list[str] | None = None) -> dict:
    """Answer with the agent or the fixed pipeline, depending on USE_AGENT."""
    from app.config import USE_AGENT
    if USE_AGENT:
        from app.agent import run_agent
        return run_agent(question, doc_ids)
    return answer_question(question, doc_ids)