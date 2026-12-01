"""Task 1 and Task 2 metrics.

UNVERIFIED: the task page only says "Recall@K (K=2,5,10) and B-Pref on the top 10 retrieved abstracts,
each normalised so that a perfect system scores 1.0, ranked by the average of the four". Formulas, the
relevance definition and the normalisation are not published; the choices below are our reading:
  * relevant = every gold pair of the claim (Supports, Refutes and NEI), because Task 2 says an
    unretrieved gold pair counts as NEI. `relevant` is a parameter, so a Supports/Refutes-only reading
    is one argument away.
  * normalised value = value / value of the ideal top-10 ranking (gold first), so claims with more
    than K gold abstracts can still reach 1.0.
  * B-pref is the trec_eval form: 1/R * sum over retrieved relevant r of (1 - min(n_r, R) / min(R, N)),
    n_r = non-relevant documents ranked above r.
"""
from __future__ import annotations

LABELS = ("Supports", "Refutes", "Not Enough Information")


def recall_at_k(ranked, relevant, k):
    """Raw recall: share of the relevant set found in the top k."""
    relevant = set(relevant)
    return len(relevant.intersection(ranked[:k])) / len(relevant) if relevant else 0.0


def bpref(ranked, relevant, nonrelevant=None, depth=10):
    """B-pref on the top `depth`. `nonrelevant=None`: every retrieved non-relevant document counts
    (complete judgements, N is effectively infinite); otherwise only that judged set counts."""
    relevant = set(relevant)
    r = len(relevant)
    if not r:
        return 0.0
    judged = None if nonrelevant is None else set(nonrelevant)
    denom = r if judged is None else min(r, len(judged))
    n_above, total = 0, 0.0
    for doc in ranked[:depth]:
        if doc in relevant:
            total += 1.0 if denom == 0 else 1.0 - min(n_above, r) / denom
        elif judged is None or doc in judged:
            n_above += 1
    return total / r


def _ideal(relevant, k):
    return list(relevant)[:k]


def normalised(metric, ranked, relevant, **kw):
    """metric(ranked) / metric(ideal ranking); the ideal ranks the gold set first."""
    ideal = metric(_ideal(sorted(relevant), kw.get("depth", 10)), relevant)
    return metric(ranked, relevant) / ideal if ideal else 0.0


def claim_scores(ranked, relevant, nonrelevant=None):
    """Normalised Recall@2/5/10 and B-pref for one claim, plus their average."""
    ranked = list(ranked)[:10]
    out = {f"recall@{k}": normalised(lambda rk, rel, k=k: recall_at_k(rk, rel, k), ranked, relevant)
           for k in (2, 5, 10)}
    out["bpref"] = (bpref(ranked, relevant, nonrelevant) /
                    bpref(sorted(relevant)[:10], relevant, nonrelevant)
                    if relevant else 0.0)
    out["avg"] = sum(out.values()) / 4
    return out


def evaluate_task1(run, qrels):
    """run: claim_id -> ranked abstract ids; qrels: claim_id -> {abstract_id: label}.
    Macro average over claims in `run` that have gold. Missing claim in run = empty ranking."""
    rows = [claim_scores(run.get(c, []), set(g)) for c, g in qrels.items()]
    return {m: sum(r[m] for r in rows) / len(rows) for m in rows[0]}


def macro_f1(gold, pred, labels=LABELS):
    f1s = []
    for lab in labels:
        tp = sum(g == lab and p == lab for g, p in zip(gold, pred))
        fp = sum(g != lab and p == lab for g, p in zip(gold, pred))
        fn = sum(g == lab and p != lab for g, p in zip(gold, pred))
        f1s.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return sum(f1s) / len(labels)


def end_to_end_macro_f1(qrels, run_labels):
    """UNVERIFIED reading of the Task 2 metric. qrels: claim -> {abs: gold label};
    run_labels: claim -> {abs: predicted label} over the retrieved top 10. Each gold pair gets the
    predicted label if retrieved, else Not Enough Information; extra retrieved pairs are ignored."""
    gold, pred = [], []
    for c, pairs in qrels.items():
        for a, lab in pairs.items():
            gold.append(lab)
            pred.append(run_labels.get(c, {}).get(a, "Not Enough Information"))
    return macro_f1(gold, pred)
