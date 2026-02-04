from fastapi import APIRouter, HTTPException
from pathlib import Path
import json

from app.config import settings
from app.core.rag.chunker import chunk_text

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{stored_filename}/chunk")
def chunk_document(stored_filename: str, chunk_size: int = 800, overlap: int = 150):
    doc_path = settings.docs_dir / stored_filename
    extracted_path = doc_path.with_suffix(doc_path.suffix + ".extracted.txt")

    if not doc_path.exists():
        raise HTTPException(status_code=404, detail="Document not found")

    if not extracted_path.exists():
        raise HTTPException(
            status_code=400,
            detail="Extracted text not found. Run /extract first.",
        )

    text = extracted_path.read_text(encoding="utf-8", errors="ignore")
    chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)

    # Build metadata-rich JSON
    payload = {
        "source": {
            "stored_filename": stored_filename,
            "original_path": str(doc_path),
            "extracted_path": str(extracted_path),
        },
        "chunking": {
            "chunk_size": chunk_size,
            "overlap": overlap,
            "total_chars": len(text),
            "num_chunks": len(chunks),
        },
        "chunks": [
            {
                "chunk_id": f"{stored_filename}::chunk::{c.chunk_index}",
                "chunk_index": c.chunk_index,
                "start_char": c.start_char,
                "end_char": c.end_char,
                "text": c.text,
            }
            for c in chunks
        ],
    }

    chunks_path = doc_path.with_suffix(doc_path.suffix + ".chunks.json")
    chunks_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "message": "chunked",
        "stored_filename": stored_filename,
        "chunks_path": str(chunks_path),
        "num_chunks": len(chunks),
        "chunk_size": chunk_size,
        "overlap": overlap,
    }
