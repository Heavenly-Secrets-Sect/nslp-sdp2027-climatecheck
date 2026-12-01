# Cycles: nslp-sdp2027-climatecheck
One card per cycle (one hypothesis, one release/round). Append only. The paper's ablation table is built from these.

```
## C<n> · <date> · release <tag>
H: <one sentence> | kill if: <criterion>
Run: <config diff vs C<n-1>>, seeds=<n>, GPU-h=<x> (ledger: <spent>/<envelope>)
Result: dev <metric> mean±CI vs baseline <b> and vs best-so-far <c>
Why: <1-2 lines: error slice or critic finding; write "unexplained" if so>
Decision: continue | pivot | park | promote   -> next H: <one line>
Needs user: none | <exact question>
```

## C0 · 2026-12-02 · release none (local Mac run, 0 GPU-h)
H: A baseline pipeline (metrics, grouped CV, BM25 and a small dense model on a candidate pool) runs end to end locally with honest numbers | kill if: n/a (setup cycle)
Run: BM25 over the full 394,269-abstract corpus with the AR/DE claim as-is; multilingual-e5-small (max_len 256) on a pool = gold of the fold + 20,000 random abstracts per seed (pool 20,508-20,553); 5-fold CV grouped by claim_id, seeds 42/123/2024, GPU-h=0 (ledger: 0/unset)
Result (Task 1, normalised avg of R@2/5/10/B-pref, mean±SD over 3 seeds; grouped CV on train, no official dev exists):
- BM25 full corpus: AR 0.002, DE 0.001 (R@10 0.003 / 0.001). The claim shares almost no tokens with English text, as expected.
- Dense e5-small on the pool (OPTIMISTIC, see below): AR avg 0.047±0.003 (R@10 0.076), DE avg 0.146±0.002 (R@10 0.197).
- BM25 restricted to the same pool (diagnostic): AR 0.012, DE 0.021.
- Task 2 floor (every pair NEI, formula unverified): macro-F1 0.186.
Why: pool numbers are optimistic (about 20.5k candidates instead of 394k, and every gold of the fold is in the pool), so the full-corpus dense number will be lower. German is far easier than Levantine Arabic for a small multilingual model. Seeds only change folds and the pool sample, since nothing is trained.
Decision: continue -> next H: full-corpus bge-m3 dense (stages index + baseline on Kaggle) gives the first honest number; fine-tune only if it is not trivially strong.
Needs user: approval to launch the Kaggle \`index\` stage (a release/pre-release); organizer answer on translate-test; registration.
