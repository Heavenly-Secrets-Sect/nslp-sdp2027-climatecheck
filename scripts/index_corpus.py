#!/usr/bin/env python
"""Full-corpus dense indexing (394,269 abstracts). Resume-safe: one fp16 shard per batch of --shard docs,
written atomically; shards that already exist are skipped. Docs are ordered by text length (longest first)
so padding is small; the order is deterministic, so shard i always holds the same documents."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from climatecheck import data, dense  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="BAAI/bge-m3")
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--shard", type=int, default=4096)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--limit", type=int, default=0, help="index only the first N docs (smoke test)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    corpus = data.load_corpus()
    texts = [data.doc_text(t, b) for t, b in zip(corpus.title, corpus.abstract)]
    order = np.argsort([-len(t) for t in texts], kind="stable")
    if a.limit:
        order = order[: a.limit]
    ids = corpus.abstract_id.to_numpy()[order]
    np.save(out / "abstract_ids.npy", ids)
    (out / "meta.json").write_text(json.dumps({"model": a.model, "max_len": a.max_len, "shard": a.shard, "n": len(ids)}))

    model = dense.load_model(a.model, a.max_len)
    _, doc_prefix = dense.prefixes(a.model)
    n_shards = -(-len(order) // a.shard)
    for i in range(n_shards):
        path = out / f"shard_{i:05d}.npy"
        if path.exists():
            continue
        part = order[i * a.shard:(i + 1) * a.shard]
        emb = dense.encode(model, [texts[k] for k in part], doc_prefix, a.batch)
        tmp = path.with_suffix(".tmp.npy")
        np.save(tmp, emb)
        tmp.rename(path)
        print(f"shard {i + 1}/{n_shards}", flush=True)
    print("index done", flush=True)


if __name__ == "__main__":
    main()
