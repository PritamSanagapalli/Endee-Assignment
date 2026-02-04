from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class DocumentMetadata(BaseModel):
    paper_id: str
    title: str
    authors: List[str]
    section: Optional[str] = "Unknown"
    chunk_index: int
    text: str # We store text in metadata for RAG

class DocumentChunk(BaseModel):
    text: str
    metadata: Dict[str, Any]

class Paper(BaseModel):
    id: str
    title: str
    author: str
    page_count: int
