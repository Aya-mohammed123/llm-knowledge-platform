from pathlib import Path
import json
from typing import Any, Dict, List

from app.config import settings
from app.core.vectorstore.bm25_store import BM25Store, simple_tokenize


def build_bm25_for_document(stored_filename: str) -> Dict[str, Any]:
    doc_path = settings.docs_dir / stored_filename
    chunks_path = doc_path.with_suffix(doc_path.suffix + ".chunks.json")

    if not chunks_path.exists():
        raise FileNotFoundError("Chunks file not found. Run /chunk first.")

    payload = json.loads(chunks_path.read_text(encoding="utf-8"))
    chunks: List[Dict[str, Any]] = payload["chunks"]

    texts = [c["text"] for c in chunks]
    tokenized = [simple_tokenize(t) for t in texts]

    metadata = []
    for c in chunks:
        metadata.append({
            "chunk_id": c["chunk_id"],
            "stored_filename": stored_filename,
            "chunk_index": c["chunk_index"],
            "start_char": c["start_char"],
            "end_char": c["end_char"],
        })

    store = BM25Store(tokenized_corpus=tokenized, metadata=metadata)

    doc_store_dir = settings.vector_dir / stored_filename
    corpus_path = doc_store_dir / "bm25_corpus.json"
    meta_path = doc_store_dir / "bm25_meta.json"
    store.save(corpus_path, meta_path)

    return {
        "message": "bm25_indexed",
        "stored_filename": stored_filename,
        "num_docs": len(metadata),
        "corpus_path": str(corpus_path),
        "meta_path": str(meta_path),
    }
