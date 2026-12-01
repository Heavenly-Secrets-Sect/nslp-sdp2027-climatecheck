"""Loading the local (git-ignored) task data and building grouped CV folds."""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data"
CORPUS = DATA / "climatecheck_publications_corpus" / "climatecheck_publications_corpus.parquet"


def load_split(lang, split="train"):
    return pd.read_parquet(DATA / "climatecheck-cl" / "data" / lang / f"{split}.parquet")


def claims_and_qrels(lang):
    """claims: claim_id -> Arabic/German claim text (the only model input);
    qrels: claim_id -> {abstract_id: label}."""
    df = load_split(lang)
    claims = df.drop_duplicates("claim_id").set_index("claim_id")["claim"].to_dict()
    qrels = {}
    for c, a, y in zip(df.claim_id, df.abstract_id, df.annotation):
        qrels.setdefault(c, {})[int(a)] = y
    return claims, qrels


def test_claims(lang):
    return load_split(lang, "test").set_index("claim_id")["claim"].to_dict()


def load_corpus(columns=("abstract_id", "title", "abstract")):
    return pd.read_parquet(CORPUS, columns=list(columns))


def doc_text(title, abstract):
    return f"{title or ''}. {abstract or ''}".strip()


def claim_groups(qrels):
    """Connected components of claims that share a gold abstract (claim_id already joins AR and DE)."""
    parent = {c: c for c in qrels}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owner = {}
    for c, gold in qrels.items():
        for a in gold:
            if a in owner:
                parent[find(c)] = find(owner[a])
            owner.setdefault(a, c)
    groups = {}
    for c in qrels:
        groups.setdefault(find(c), []).append(c)
    return list(groups.values())


def grouped_folds(qrels, n_folds=5, seed=0, share_gold=False):
    """Fold index per claim. Groups = one claim_id (AR and DE rows share it, so both languages land in
    the same fold). `share_gold=True` also merges claims with a common gold abstract, but on this data
    that makes one component of 374 of 780 claims (fold 0 would hold 48%), so it is off by default.
    Whole groups go to the currently smallest fold (seeded shuffle, biggest first)."""
    groups = claim_groups(qrels) if share_gold else [[c] for c in qrels]
    random.Random(seed).shuffle(groups)
    groups.sort(key=len, reverse=True)  # stable: big groups first, ties keep the shuffled order
    sizes, fold_of = [0] * n_folds, {}
    for g in groups:
        f = sizes.index(min(sizes))
        sizes[f] += len(g)
        fold_of.update({c: f for c in g})
    return fold_of
