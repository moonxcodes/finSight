"""Shapes of FinSight's API requests and responses."""
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500,
                          examples=["What was Infosys's profit for the year in FY25?"])
    doc_ids: list[str] | None = Field(default=None, examples=[["infosys_fy25"]])


class Citation(BaseModel):
    doc_id: str
    page: int
    snippet: str
    ref: int = 0  # the number in the answer's tag, e.g. 3 for [S3]

class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    tools_used: list[str] = []


class DocumentInfo(BaseModel):
    doc_id: str
    chunks: int