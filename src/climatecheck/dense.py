"""Dense bi-encoder helpers (multilingual-e5 or bge-m3 through sentence-transformers)."""
from __future__ import annotations

import numpy as np

PREFIX = {"e5": ("query: ", "passage: "), "bge": ("", "")}


def prefixes(model_name):
    return PREFIX["e5" if "e5" in model_name.lower() else "bge"]


def load_model(name, max_len, device=None):
    import torch
    from sentence_transformers import SentenceTransformer
    device = device or ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    model = SentenceTransformer(name, device=device)
    model.max_seq_length = max_len
    if device == "cuda":
        model.half()
    return model


def encode(model, texts, prefix="", batch_size=64):
    """L2-normalised float16 embeddings (cosine = dot product)."""
    emb = model.encode([prefix + t for t in texts], batch_size=batch_size, normalize_embeddings=True,
                       convert_to_numpy=True, show_progress_bar=False)
    return emb.astype(np.float16)
