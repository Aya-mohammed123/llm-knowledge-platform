from fastapi import APIRouter, HTTPException
from pathlib import Path
from app.config import settings
from app.core.rag.extractors import extract_text
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{stored_filename}/extract")
def extract_document_text(stored_filename: str):
    doc_path = settings.docs_dir / stored_filename

    if not doc_path.exists():
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        text, source_type = extract_text(doc_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # save extracted text for later chunking
    extracted_path = doc_path.with_suffix(doc_path.suffix + ".extracted.txt")
    extracted_path.write_text(text, encoding="utf-8", errors="ignore")

    return {
        "message": "extracted",
        "stored_filename": stored_filename,
        "source_type": source_type,
        "extracted_path": str(extracted_path),
        "text_chars": len(text),
    }
