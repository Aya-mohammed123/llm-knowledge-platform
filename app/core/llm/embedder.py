from typing import List
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer


class Embedder:
    """
    Torch-free embedder (works on Python 3.14).
    Produces fixed-size vectors using hashing trick.
    """

    def __init__(self, dim: int = 1024):
        self.dim = dim
        self.vectorizer = HashingVectorizer(
            n_features=dim,
            alternate_sign=False,  # keep values stable
            norm=None,
            lowercase=True,
        )

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        # sparse matrix -> dense float32
        X = self.vectorizer.transform(texts)
        dense = X.toarray().astype(np.float32)

        # normalize to unit vectors (cosine-friendly)
        norms = np.linalg.norm(dense, axis=1, keepdims=True) + 1e-12
        return dense / norms
