from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.search_service import search_document

router = APIRouter(prefix="/search", tags=["search"])


class SearchRequest(BaseModel):
    stored_filename: str = Field(..., description="The stored PDF/TXT/MD filename")
    query: str = Field(..., min_length=2)
    top_k: int = Field(default=5, ge=1, le=20)
    dim: int = Field(default=1024)


@router.post("")
def search(req: SearchRequest):
    try:
        return search_document(
            stored_filename=req.stored_filename,
            query=req.query,
            top_k=req.top_k,
            dim=req.dim,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
