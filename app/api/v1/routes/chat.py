from __future__ import annotations

import re
from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.llm.groq_client import GroqClient
from app.core.rag.prompting import build_rag_messages
from app.services.retrieval_service import retrieve_chunks_for_rag

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    stored_filename: str
    query: str
    top_k: int = 5
    dim: int = 1024
    alpha: float = 0.6
    faiss_k: int = 20
    bm25_k: int = 20


class Citation(BaseModel):
    chunk_id: str


class ChatResponse(BaseModel):
    stored_filename: str
    query: str
    answer: str
    citations: List[Citation]


def extract_citations(answer: str, stored_filename: str) -> List[str]:
    full_ids = re.findall(r"\[([^\[\]]+::chunk::\d+)\]", answer)

    short_ids = re.findall(r"\[(chunk_\d+)\]", answer)

    normalized = []
    for s in short_ids:
        m = re.match(r"chunk_(\d+)", s)
        if m:
            normalized.append(f"{stored_filename}::chunk::{m.group(1)}")

    return sorted(set(full_ids + normalized))


@router.post("", response_model=ChatResponse, operation_id="chat_v1")
def chat(req: ChatRequest) -> ChatResponse:
    try:
        result = retrieve_chunks_for_rag(
            stored_filename=req.stored_filename,
            query=req.query,
            top_k=req.top_k,
            dim=req.dim,
            alpha=req.alpha,
            faiss_k=req.faiss_k,
            bm25_k=req.bm25_k,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Retrieval failed: {e}")

    chunks = result["chunks"] if isinstance(result, dict) else result
    if not chunks:
        raise HTTPException(status_code=404, detail="No chunks retrieved.")

    messages = build_rag_messages(req.query, chunks)

    client = GroqClient()
    resp = client.chat(messages=messages)

    answer = client.extract_text(resp).strip()
    cited = extract_citations(answer, stored_filename=req.stored_filename)

    return ChatResponse(
        stored_filename=req.stored_filename,
        query=req.query,
        answer=answer,
        citations=[Citation(chunk_id=c) for c in cited],
    )
