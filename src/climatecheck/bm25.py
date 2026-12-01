"""Sparse BM25 over the English corpus with the AR/DE claim as-is (no translation: expected weak)."""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
from sklearn.feature_extraction.text import CountVectorizer


class BM25:
    def __init__(self, texts, k1=1.2, b=0.75):
        self.vec = CountVectorizer(lowercase=True, token_pattern=r"(?u)\b\w+\b", dtype=np.float32)
        tf = self.vec.fit_transform(texts).tocsr()
        n = tf.shape[0]
        df = np.bincount(tf.indices, minlength=tf.shape[1])
        self.idf = np.log(1 + (n - df + 0.5) / (df + 0.5)).astype(np.float32)
        dl = np.asarray(tf.sum(1)).ravel()
        norm = k1 * (1 - b + b * dl / dl.mean())
        rows = np.repeat(np.arange(n), np.diff(tf.indptr))
        tf.data = tf.data * (k1 + 1) / (tf.data + norm[rows]) * self.idf[tf.indices]
        self.w = tf.tocsc()  # docs x terms, BM25 weight per cell

    def scores(self, query):
        """Score of every document for one query string (all zeros if no term is in the vocabulary)."""
        ids = [self.vec.vocabulary_[t] for t in set(self.vec.build_analyzer()(query)) if t in self.vec.vocabulary_]
        if not ids:
            return np.zeros(self.w.shape[0], dtype=np.float32)
        return np.asarray(self.w[:, ids].sum(1)).ravel()


def top_k(scores, k=10, allowed=None):
    """Indices of the k best scores (restricted to `allowed` row indices if given); ties by index."""
    idx = np.arange(len(scores)) if allowed is None else np.asarray(allowed)
    s = scores[idx]
    order = np.lexsort((idx, -s))[:k]
    return idx[order]
