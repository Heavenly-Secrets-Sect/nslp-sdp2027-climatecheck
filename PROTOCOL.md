# PROTOCOL: nslp-sdp2027-climatecheck
Version: v1 (set at Khởi động; bump to v2 at Chốt). Frozen: 2026-12-02, code at commit 14b44f3 (metrics UNVERIFIED, see below).

## Frozen evaluation protocol (changes go in the log below, never silently)
- Primary metric and tie-break: Task 1 = average of normalised Recall@2, Recall@5, Recall@10 and B-pref on the top 10 (`climatecheck.metrics`), reported per language (AR and DE are ranked separately); tie-break Recall@10. Task 2 = end-to-end macro-F1 (unretrieved gold pair counts as NEI), secondary. The official formulas are NOT published on the task page: our reading (relevant = all gold pairs incl. NEI; normalised by the ideal top-10 ranking; trec_eval B-pref) is UNVERIFIED and is re-checked against the Codabench Evaluation tab after registration.
- Selection data and grouping (group by target / document / painting / scenario, never by row): 5-fold CV over the 780 train claims, grouped by claim_id (AR and DE of a claim share a fold). Merging claims that share a gold abstract is implemented (`share_gold=True`) but off: it yields one component of 374 of 780 claims. Untrained retrievers are not affected by leakage; for fine-tuned ones the folds must be re-checked for abstract overlap.
- Dev use: repeated grouped CV on train for selection; no official dev set exists (test has no gold), so there is no second check (see change log). Official dev: no.
- Seeds: exploration 3 (42, 123, 2024); candidates 5 (42, 123, 2024, 7, 99). Same seeds for every compared arm. A seed fixes the fold split and the random pool sample.
- Selection rule: adopt a change only if the mean gain exceeds 1 SD of the reference AND the paired CI excludes 0, on grouped CV and on official dev, same direction.
- Variant budget before Chốt: 8 (count every variant tried, failures included). Used so far: 2 (C0: BM25, dense e5-small on a pool; BM25 on the pool is a diagnostic, not counted).
- Confirmatory hypotheses (at most 3): H1 full-corpus bge-m3 dense beats BM25 on the AR/DE claim as-is by at least 3 points of Recall@10 on CV. H2 fine-tuning the dense retriever on the 780 claims raises the Task 1 average by more than 1 SD. H3 a fine-tuned cross-encoder reranker raises the Task 1 average by at least 1 point over H2's best retriever.
- Final-submission rule (which system, chosen how, fixed before any test score is seen): per language, the variant with the highest mean CV Task 1 average (over 5 seeds) among those that passed the selection rule, retrained on all 780 claims; ties go to the cheaper variant. Chosen on CV only, before any test or leaderboard score is seen.
- Official submission limits for this task: UNVERIFIED (task page gives none; Codabench rules are visible only after registration approval). Provisional JSONL files are not a submission format.
- Exploratory work is labelled exploratory and gets no p-values. Never use a leaderboard as a dev set.

## Change log (append only)
| Date | What changed | Why | Had results been seen? | Effect on conclusions |
|---|---|---|---|---|
| 2026-12-02 | Selection rule: the 'official dev' clause cannot apply | No gold-labelled official dev exists for this task | No | Selection uses grouped CV only; a CI check across seeds replaces the second dev check |
