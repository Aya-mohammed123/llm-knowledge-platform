from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from pathlib import Path

from app.config import settings
from app.services.hybrid_search_service import hybrid_search_document

router = APIRouter(prefix="/hybrid-search", tags=["search"])


class HybridSearchRequest(BaseModel):
    stored_filename: str = Field(...)
    query: str = Field(...)
    top_k: int = Field(default=5, ge=1, le=20)
    dim: int = Field(default=1024)
    alpha: float = Field(default=0.6, ge=0.0, le=1.0)
    faiss_k: int = Field(default=20, ge=1, le=50)
    bm25_k: int = Field(default=20, ge=1, le=50)


@router.post("")
def hybrid_search(req: HybridSearchRequest):
    try:
        # Your project currently saves FAISS as: index.faiss
        faiss_path = Path(settings.vector_dir) / req.stored_filename / "index.faiss"
        bm25_corpus_path = Path(settings.vector_dir) / req.stored_filename / "bm25_corpus.json"
        bm25_meta_path = Path(settings.vector_dir) / req.stored_filename / "bm25_meta.json"
        meta_path = Path(settings.vector_dir) / req.stored_filename / "meta.json"

        # Debug (optional)
        print("DEBUG faiss_path =", faiss_path, "exists?", faiss_path.exists())
        print("DEBUG bm25_corpus_path =", bm25_corpus_path, "exists?", bm25_corpus_path.exists())
        print("DEBUG bm25_meta_path =", bm25_meta_path, "exists?", bm25_meta_path.exists())
        print("DEBUG meta_path =", meta_path, "exists?", meta_path.exists())

        # If you want to fail early with a clear message
        if not faiss_path.exists():
            raise FileNotFoundError(
                f"FAISS index not found at: {faiss_path}. Run /documents/{{file}}/index first."
            )

        return hybrid_search_document(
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
