#!/usr/bin/env python
"""Full-corpus dense baseline from the shards written by index_corpus.py: honest (non-pool) Task 1 numbers
on the 780 train claims per language, grouped-CV style per-seed/per-fold report, and PROVISIONAL top-10
lists for the test claims (format UNVERIFIED: the Codabench submission format is not known yet)."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from climatecheck import data, dense, evalcv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shards", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--langs", nargs="+", default=["ar", "de"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 123, 2024])
    a = ap.parse_args()
    shards, out = Path(a.shards), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads((shards / "meta.json").read_text())
    ids = np.load(shards / "abstract_ids.npy")
    files = sorted(shards.glob("shard_*.npy"))
    n_shards = -(-meta["n"] // meta["shard"])
    if len(files) != n_shards:
        sys.exit(f"index incomplete: {len(files)}/{n_shards} shards")  # non-zero exit, run index again
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    emb = torch.from_numpy(np.concatenate([np.load(f) for f in files])).to(dev)

    model = dense.load_model(meta["model"], meta["max_len"])
    qpre, _ = dense.prefixes(meta["model"])

    def top10(texts):
        q = torch.from_numpy(dense.encode(model, texts, qpre)).to(dev)
        return [[int(ids[j]) for j in row] for row in (q @ emb.T).topk(10, dim=1).indices.cpu().numpy()]

    summary = {}
    with open(out / "provisional_test_dense.jsonl", "w") as fh:
        fh.write(json.dumps({"_note": "PROVISIONAL UNVERIFIED format, not a Codabench submission file"}) + "\n")
        for lang in a.langs:
            claims, qrels = data.claims_and_qrels(lang)
            run = dict(zip(claims, top10(list(claims.values()))))
            per_seed = {}
            for s in a.seeds:
                fm = evalcv.per_fold(run, qrels, data.grouped_folds(qrels, 5, s))
                per_seed[s] = evalcv.mean_over_folds(fm)
            summary[lang] = evalcv.summarise(per_seed)
            print(lang, {m: round(v[0], 4) for m, v in summary[lang].items()}, flush=True)
            test = data.test_claims(lang)
            for c, top in zip(test, top10(list(test.values()))):
                fh.write(json.dumps({"claim_id": c, "lang": lang, "abstract_ids": top}) + "\n")
    (out / "results.json").write_text(json.dumps({"model": meta["model"], "corpus_docs": meta["n"], "dense-full": summary}))


if __name__ == "__main__":
    main()
