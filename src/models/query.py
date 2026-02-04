from pydantic import BaseModel
from typing import List, Optional

class QueryRequest(BaseModel):
    question: str
    paper_ids: Optional[List[str]] = None
    model: Optional[str] = None

class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]
