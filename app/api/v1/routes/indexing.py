from fastapi import APIRouter, HTTPException
from app.services.indexing_service import build_index_for_document

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{stored_filename}/index")
def index_document(stored_filename: str, dim: int = 1024):
    try:
        return build_index_for_document(stored_filename, dim=dim)
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
