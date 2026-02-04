from fastapi import APIRouter, HTTPException
from app.services.bm25_indexing_service import build_bm25_for_document

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{stored_filename}/bm25-index")
def bm25_index_document(stored_filename: str):
    try:
        return build_bm25_for_document(stored_filename)
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
