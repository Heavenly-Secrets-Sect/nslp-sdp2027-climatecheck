"""Turn a retrieval run into per-fold, per-seed Task 1 numbers."""
from __future__ import annotations

import numpy as np

from .metrics import evaluate_task1

METRICS = ("recall@2", "recall@5", "recall@10", "bpref", "avg")


def per_fold(run, qrels, fold_of, n_folds=5):
    """fold -> metrics, evaluated on the claims of that fold only."""
    out = {}
    for f in range(n_folds):
        part = {c: g for c, g in qrels.items() if fold_of[c] == f}
        out[f] = evaluate_task1(run, part)
    return out


def mean_over_folds(fold_metrics):
    return {m: float(np.mean([v[m] for v in fold_metrics.values()])) for m in METRICS}


def summarise(per_seed):
    """per_seed: seed -> metrics dict. Returns metric -> (mean, sd) over seeds (sd=0 for one seed)."""
    return {m: (float(np.mean([v[m] for v in per_seed.values()])),
                float(np.std([v[m] for v in per_seed.values()], ddof=1)) if len(per_seed) > 1 else 0.0)
            for m in METRICS}
