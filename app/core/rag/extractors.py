from pathlib import Path
from typing import Tuple
from pypdf import PdfReader


def extract_text_from_txt_md(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def extract_text_from_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    parts = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")
    return "\n".join(parts)

def extract_text(path: Path) -> Tuple[str, str]:
    """
    Returns: (text, mime_type-like label)
    """
    ext = path.suffix.lower()
    if ext in [".txt", ".md"]:
        return extract_text_from_txt_md(path), "text/plain"
    if ext == ".pdf":
        return extract_text_from_pdf(path), "application/pdf"
    raise ValueError(f"Unsupported file type: {ext}")