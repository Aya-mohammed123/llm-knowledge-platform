from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List
import json
import re

from rank_bm25 import BM25Okapi



def simple_tokenize(text: str) -> List[str]:
    # simple + fast tokenizer (good enough for v1)
    text = text.lower()
    return re.findall(r"[a-z0-9]+", text)


@dataclass
class BM25SearchResult:
    score: float
    metadata: Dict[str, Any]


class BM25Store:
    def __init__(self, tokenized_corpus: List[List[str]], metadata: List[Dict[str, Any]]):
        self.tokenized_corpus = tokenized_corpus
        self.metadata = metadata
        self.bm25 = BM25Okapi(tokenized_corpus)

    def search(self, query: str, top_k: int = 5) -> List[BM25SearchResult]:
        q_tokens = simple_tokenize(query)
        scores = self.bm25.get_scores(q_tokens)

        # get top indices
        top_idxs = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        results: List[BM25SearchResult] = []
        for i in top_idxs:
            results.append(BM25SearchResult(score=float(scores[i]), metadata=self.metadata[i]))
        return results

    def save(self, corpus_path: Path, meta_path: Path) -> None:
        corpus_path.parent.mkdir(parents=True, exist_ok=True)
        corpus_path.write_text(json.dumps(self.tokenized_corpus, ensure_ascii=False), encoding="utf-8")
        meta_path.write_text(json.dumps(self.metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, corpus_path: Path, meta_path: Path) -> "BM25Store":
        tokenized_corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
        metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        return cls(tokenized_corpus=tokenized_corpus, metadata=metadata)
