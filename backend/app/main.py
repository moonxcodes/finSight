"""FinSight API."""

from fastapi.middleware.cors import CORSMiddleware

from app.config import FRONTEND_ORIGINS, REPORTS_DIR

from fastapi import FastAPI, HTTPException

from app.rag import answer
from app.schemas import AskRequest, AskResponse, Citation, DocumentInfo
from app.store import get_collection

app = FastAPI(title="FinSight API", version="0.1.0",
              description="Ask questions about company annual reports, with page citations.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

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

    # 2. Retrieve, generate and build citations (all in app/rag.py)
    result = answer(req.question, req.doc_ids)
    return AskResponse(answer=result["answer"],
                       citations=[Citation(**c) for c in result["citations"]],
                       tools_used=result.get("tools_used", []))