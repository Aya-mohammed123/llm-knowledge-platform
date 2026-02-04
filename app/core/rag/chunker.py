from dataclasses import dataclass
from typing import List


@dataclass
class Chunk:
    text: str
    start_char: int
    end_char: int
    chunk_index: int


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[Chunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be > 0")
    if overlap < 0:
        raise ValueError("overlap must be >= 0")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: List[Chunk] = []
    start = 0
    idx = 0
    n = len(text)

    while start < n:
        end = min(start + chunk_size, n)
        chunk_str = text[start:end].strip()

        if chunk_str:
            chunks.append(
                Chunk(
                    text=chunk_str,
                    start_char=start,
                    end_char=end,
                    chunk_index=idx,
                )
            )
            idx += 1

        next_start = end - overlap

        # critical safety: must always move forward
        if next_start <= start:
            next_start = end  # no overlap fallback

        start = next_start

    return chunks
