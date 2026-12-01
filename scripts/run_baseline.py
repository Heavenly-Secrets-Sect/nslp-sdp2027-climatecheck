#!/usr/bin/env python
"""Local baselines: BM25 on the full corpus and a dense bi-encoder on a candidate pool.

Dense numbers are OPTIMISTIC: the pool holds every gold abstract of the fold plus a random sample of the
corpus, so there are far fewer distractors than in the 394,269-abstract corpus. Usage: see README.md.
"""
import argparse
import csv
import datetime
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from climatecheck import bm25, data, dense, evalcv, metrics  # noqa: E402

RUNS_FIELDS = "run_id,date,commit,cycle,variant,seed,split,fold,metric,value,gpu_hours,notes,data_hash".split(",")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", nargs="+", default=["ar", "de"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 123, 2024])
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--pool", type=int, default=20000, help="random corpus abstracts per seed in the dense pool")
    ap.add_argument("--model", default="intfloat/multilingual-e5-small")
    ap.add_argument("--max-len", type=int, default=256)
    ap.add_argument("--skip-dense", action="store_true")
    ap.add_argument("--write-test", action="store_true", help="BM25 top-10 for the test claims (provisional format)")
    ap.add_argument("--out", default=str(ROOT / "outputs"))
    ap.add_argument("--no-runs-csv", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    corpus = data.load_corpus()
    ids = corpus.abstract_id.to_numpy()
    texts = [data.doc_text(t, b) for t, b in zip(corpus.title, corpus.abstract)]
    pos = {int(i): k for k, i in enumerate(ids)}
    print(f"corpus {len(ids)} docs ({time.time() - t0:.0f}s)", flush=True)

    claims, qrels, folds = {}, {}, {}
    for lang in a.langs:
        claims[lang], qrels[lang] = data.claims_and_qrels(lang)
        folds[lang] = {s: data.grouped_folds(qrels[lang], a.folds, s) for s in a.seeds}
    gold_of_fold = lambda lang, seed, f: sorted({x for c, g in qrels[lang].items() if folds[lang][seed][c] == f for x in g})  # noqa: E731
    pools = {}  # (seed, fold) -> corpus row indices; same pool for AR and DE (same gold, same folds)
    rng_sample = {s: np.random.default_rng(s).choice(len(ids), a.pool, replace=False) for s in a.seeds}
    for s in a.seeds:
        for f in range(a.folds):
            g = [pos[x] for x in gold_of_fold(a.langs[0], s, f)]
            pools[(s, f)] = np.union1d(rng_sample[s], g)
    pool_sizes = sorted({len(p) for p in pools.values()})
    results = {}  # (variant, lang) -> seed -> {"folds": {...}, "mean": {...}}

    # BM25 over the full corpus, claim as-is. No training, so seeds only change the fold split.
    t0 = time.time()
    bm = bm25.BM25(texts)
    print(f"bm25 index ({time.time() - t0:.0f}s), vocab {len(bm.vec.vocabulary_)}", flush=True)
    full, pooled, score_cache = {}, {}, {}
    for lang in a.langs:
        for c, text in claims[lang].items():
            score_cache[(lang, c)] = bm.scores(text)
    for lang in a.langs:
        full[lang] = {c: [int(ids[i]) for i in bm25.top_k(score_cache[(lang, c)], 10)] for c in claims[lang]}
        for s in a.seeds:
            fm = evalcv.per_fold(full[lang], qrels[lang], folds[lang][s], a.folds)
            results.setdefault(("bm25-full", lang), {})[s] = {"folds": fm, "mean": evalcv.mean_over_folds(fm)}
            run = {c: [int(ids[i]) for i in bm25.top_k(score_cache[(lang, c)], 10, pools[(s, folds[lang][s][c])])]
                   for c in claims[lang]}
            fm = evalcv.per_fold(run, qrels[lang], folds[lang][s], a.folds)
            results.setdefault(("bm25-pool", lang), {})[s] = {"folds": fm, "mean": evalcv.mean_over_folds(fm)}
    if a.write_test:
        write_provisional(out / "provisional_test_bm25.jsonl", bm, ids, a.langs)
    del bm, score_cache

    if not a.skip_dense:
        model = dense.load_model(a.model, a.max_len)
        qpre, dpre = dense.prefixes(a.model)
        need = sorted(set(np.concatenate([*rng_sample.values(), *pools.values()]).tolist()))
        t0 = time.time()
        emb = embed_cached(model, a.model, a.max_len, dpre, need, ids, texts, out)
        print(f"dense docs {len(need)} embedded ({time.time() - t0:.0f}s)", flush=True)
        row_of = {k: j for j, k in enumerate(need)}
        for lang in a.langs:
            cids = list(claims[lang])
            q = dense.encode(model, [claims[lang][c] for c in cids], qpre).astype(np.float32)
            for s in a.seeds:
                run = {}
                for c, qv in zip(cids, q):
                    pool = pools[(s, folds[lang][s][c])]
                    sc = emb[[row_of[k] for k in pool]].astype(np.float32) @ qv
                    run[c] = [int(ids[pool[i]]) for i in np.argsort(-sc, kind="stable")[:10]]
                fm = evalcv.per_fold(run, qrels[lang], folds[lang][s], a.folds)
                results.setdefault(("dense-pool", lang), {})[s] = {"folds": fm, "mean": evalcv.mean_over_folds(fm)}
                if s == a.seeds[0]:
                    nei = {c: {x: "Not Enough Information" for x in r} for c, r in run.items()}
                    results[("task2-all-NEI-floor", lang)] = {"e2e_macro_f1": metrics.end_to_end_macro_f1(qrels[lang], nei)}

    report(results, a, pool_sizes, out)


def embed_cached(model, name, max_len, prefix, need, ids, texts, out):
    key = hashlib.sha1(f"{name}|{max_len}|{len(ids)}".encode()).hexdigest()[:10]
    path = ROOT / "data" / "cache" / f"emb_{key}.npz"
    have = {}
    if path.exists():
        z = np.load(path)
        have = dict(zip(z["rows"].tolist(), z["emb"]))
    todo = [k for k in need if k not in have]
    if todo:
        new = dense.encode(model, [texts[k] for k in todo], prefix)
        have.update(zip(todo, new))
        path.parent.mkdir(exist_ok=True)
        np.savez(path, rows=np.array(list(have)), emb=np.stack(list(have.values())))
    return np.stack([have[k] for k in need])


def write_provisional(path, bm, ids, langs):
    """PROVISIONAL, UNVERIFIED format: the Codabench submission format is unknown until registration."""
    with open(path, "w") as fh:
        fh.write(json.dumps({"_note": "PROVISIONAL UNVERIFIED format, not a Codabench submission file"}) + "\n")
        for lang in langs:
            for c, text in data.test_claims(lang).items():
                top = [int(ids[i]) for i in bm25.top_k(bm.scores(text), 10)]
                fh.write(json.dumps({"claim_id": c, "lang": lang, "abstract_ids": top}) + "\n")


def report(results, a, pool_sizes, out):
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    dirty = "+dirty" if subprocess.run(["git", "status", "--porcelain", "src", "scripts"], capture_output=True,
                                       text=True, cwd=ROOT).stdout.strip() else ""
    dh = hashlib.sha1(b"".join((data.DATA / "climatecheck-cl" / "data" / lg / "train.parquet").read_bytes()
                               for lg in a.langs)).hexdigest()[:10]
    today = datetime.date.today().isoformat()
    rows, summary = [], {}
    for (variant, lang), per_seed in results.items():
        if variant.startswith("task2"):
            summary[f"{variant}/{lang}"] = per_seed
            rows.append(dict(run_id=f"C0-{variant}-{lang}", variant=f"{variant}-{lang}", seed="-", fold="all",
                             metric="e2e_macro_f1", value=round(per_seed["e2e_macro_f1"], 4),
                             notes="trivial floor: every retrieved pair labelled NEI; formula UNVERIFIED"))
            continue
        summ = evalcv.summarise({s: v["mean"] for s, v in per_seed.items()})
        summary[f"{variant}/{lang}"] = {"mean_sd_over_seeds": summ,
                                         "per_seed_fold": {s: v["folds"] for s, v in per_seed.items()}}
        note = {"bm25-full": "full corpus 394269 docs, claim as-is, no translation",
                "bm25-pool": f"BM25 restricted to dense pool; OPTIMISTIC; pool sizes {pool_sizes[0]}-{pool_sizes[-1]}",
                "dense-pool": f"{a.model} max_len {a.max_len}; OPTIMISTIC pool {pool_sizes[0]}-{pool_sizes[-1]} "
                              f"(= fold gold + {a.pool} random)"}[variant]
        for s, v in per_seed.items():
            for m in evalcv.METRICS:
                rows.append(dict(run_id=f"C0-{variant}-{lang}-s{s}", variant=f"{variant}-{lang}", seed=s, fold="mean5",
                                 metric=m, value=round(v["mean"][m], 4), notes=note))
        print(f"{variant:11s} {lang}  " + "  ".join(f"{m} {summ[m][0]:.3f}±{summ[m][1]:.3f}" for m in evalcv.METRICS))
    for k, v in summary.items():
        if k.startswith("task2"):
            print(k, round(v["e2e_macro_f1"], 4))
    (out / "results.json").write_text(json.dumps(summary, indent=1, default=str))
    if not a.no_runs_csv:
        path = ROOT / "runs.csv"
        with open(path, "a", newline="") as fh:
            w = csv.DictWriter(fh, RUNS_FIELDS)
            for r in rows:
                w.writerow({**dict(date=today, commit=sha + dirty, cycle="C0", split="grouped5cv-train",
                                   gpu_hours=0, data_hash=dh), **r})


if __name__ == "__main__":
    main()
