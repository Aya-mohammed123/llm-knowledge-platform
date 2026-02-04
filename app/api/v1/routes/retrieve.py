from fastapi import APIRouter, HTTPException

from app.models.retrieval import RetrieveRequest, RetrieveResponse
from app.services.retrieval_service import retrieve_chunks_for_rag

router = APIRouter(prefix="/retrieve", tags=["retrieval"])


@router.post("", response_model=RetrieveResponse)
def retrieve(req: RetrieveRequest):
    try:
        return retrieve_chunks_for_rag(
            stored_filename=req.stored_filename,
            query=req.query,
            top_k=req.top_k,
            dim=req.dim,
            alpha=req.alpha,
            faiss_k=req.faiss_k,
            bm25_k=req.bm25_k,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
