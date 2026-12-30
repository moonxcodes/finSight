"""FinSight API."""
from collections import Counter
from functools import lru_cache

from fastapi.responses import RedirectResponse
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import FRONTEND_ORIGINS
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

@lru_cache(maxsize=1)
def doc_chunk_counts() -> dict[str, int]:
    """How many chunks each report has in the vector store (read once, then cached)."""
    metas = get_collection().get(include=["metadatas"])["metadatas"]
    return dict(sorted(Counter(m["doc_id"] for m in metas).items()))

@app.get("/", include_in_schema=False)
def root():
    """Send visitors of the base URL to the interactive API docs."""
    return RedirectResponse(url="/docs")

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents", response_model=list[DocumentInfo])
def list_documents():
    return [DocumentInfo(doc_id=d, chunks=n) for d, n in doc_chunk_counts().items()]


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    # 1. Reject reports we don't have (404, as in Backend Day 1)
    if req.doc_ids:
        unknown = [d for d in req.doc_ids if d not in doc_chunk_counts()]
        if unknown:
            raise HTTPException(status_code=404, detail=f"Unknown report(s): {unknown}")

    # 2. Retrieve, generate and build citations (all in app/rag.py)
    result = answer(req.question, req.doc_ids)
    return AskResponse(answer=result["answer"],
                       citations=[Citation(**c) for c in result["citations"]],
                       tools_used=result.get("tools_used", []))