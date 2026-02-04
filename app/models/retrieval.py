from pydantic import BaseModel, Field
from typing import List, Optional


class RetrieveRequest(BaseModel):
    stored_filename: str
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    dim: int = Field(default=1024)
    alpha: float = Field(default=0.6, ge=0.0, le=1.0)
    faiss_k: int = Field(default=20, ge=1, le=50)
    bm25_k: int = Field(default=20, ge=1, le=50)


class RetrievedChunk(BaseModel):
    chunk_id: str
    chunk_index: int
    start_char: int
    end_char: int
    score: float
    text: str


class RetrieveResponse(BaseModel):
    stored_filename: str
    query: str
    top_k: int
    alpha: float
    chunks: List[RetrievedChunk]
