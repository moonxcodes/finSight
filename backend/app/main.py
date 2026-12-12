"""FinSight API."""
import re

from fastapi import FastAPI, HTTPException

from app.config import REPORTS_DIR
from app.llm import NOT_FOUND, generate_answer
from app.retriever import retrieve
from app.schemas import AskRequest, AskResponse, Citation, DocumentInfo
from app.store import get_collection

app = FastAPI(title="FinSight API", version="0.1.0",
              description="Ask questions about company annual reports, with page citations.")


def known_doc_ids() -> list[str]:
    return sorted(p.stem for p in REPORTS_DIR.glob("*.pdf"))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents", response_model=list[DocumentInfo])
def list_documents():
    col = get_collection()
    return [
        DocumentInfo(doc_id=d, chunks=len(col.get(where={"doc_id": d}, include=[])["ids"]))
        for d in known_doc_ids()
    ]


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    # 1. Reject reports we don't have (404, as in Backend Day 1)
    if req.doc_ids:
        unknown = [d for d in req.doc_ids if d not in known_doc_ids()]
        if unknown:
            raise HTTPException(status_code=404, detail=f"Unknown report(s): {unknown}")

    # 2. Retrieve, 3. generate
    chunks = retrieve(req.question, req.doc_ids)
    answer = generate_answer(req.question, chunks)

    # 4. Keep only the excerpts the answer actually cited, e.g. [2] -> chunks[1]
    if answer == NOT_FOUND:
        return AskResponse(answer=answer, citations=[])
    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})
    citations = [
        Citation(doc_id=chunks[n - 1]["doc_id"], page=chunks[n - 1]["page"],
                 snippet=chunks[n - 1]["text"][:300])
        for n in cited if 1 <= n <= len(chunks)
    ]
    return AskResponse(answer=answer, citations=citations)