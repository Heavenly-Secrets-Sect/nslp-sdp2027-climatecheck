# STATUS: nslp-sdp2027-climatecheck
Last updated: 2026-12-02. Update this file at the end of every working session. Research details: RESEARCH.md.

## Task
- NSLP-SDP 2027 ClimateCheck: https://nfdi4ds.github.io/nslp-sdp-2027/docs/climatecheck_shared_task.html
- Platform: Codabench 18711: registration REQUIRES organizer approval. Testing phase from 24 Nov 2026 to 4 Jan 2027 07:00 (GMT+7).
- Data: HF rabuahmad/climatecheck-cl (public, cc-by-nc-4.0, ~10 MB): Arabic (Levantine) and German claims, 956 claims (780 train, 176 test), 3,023 train and 1,904 test claim-abstract pairs; test has claims only. HF rabuahmad/climatecheck_publications_corpus (apache-2.0, ~0.9 GB parquet): 394,269 English abstracts. Local copies in data/ (gitignored).
- Metric: Task 1 (retrieve top-10 abstracts per claim): Recall@2/5/10 and B-pref, ranked by their normalised average. Task 2 (Supports / Refutes / Not Enough Information): end-to-end macro-F1 over all gold pairs. Arabic and German are scored and ranked separately.
- Rules: Input must be only the Arabic or German claims: using the original English claims or mapping translations back to them is NOT allowed. Releasing the code is MANDATORY (public link by 4 Jan 2027, otherwise excluded from ranking). Open-source models encouraged, closed-source and external training resources allowed. Task 1 only, or both tasks; AR, DE or both.
- Dates: System and code link 4 Jan 2027; paper 11 Jan; notification 8 Feb; camera-ready 16 Feb. Double-blind (the code link is for organizers only).

## Current state
- Phase: Khởi động (baseline pipeline done locally; registration and Kaggle runs pending)
- Built (2026-12-02): metrics with unit tests (`src/climatecheck/metrics.py`), grouped 5-fold CV x 3 seeds, BM25 and dense-on-pool baselines (`scripts/run_baseline.py`), designed-not-run Kaggle stages `index` and `baseline` (`run_kaggle.sh`, `scripts/index_corpus.py`, `scripts/kaggle_baseline.py`). `kaggle-run.yml` stays on STAGE=smoke.
- Test gold is denser than train (~10.8 vs 3.9 pairs per claim).
- Numbers (C0, Task 1 normalised average, 3 seeds, grouped CV on train; metric formulas UNVERIFIED):
  - BM25 full corpus, claim as-is: AR 0.002, DE 0.001.
  - multilingual-e5-small on a ~20.5k pool (OPTIMISTIC): AR 0.047 (R@10 0.076), DE 0.146 (R@10 0.197).
  - Task 2 all-NEI floor: macro-F1 0.186. Prior context: ClimateCheck 2026 baseline 0.431 (English task, not comparable).

## Next step
- Register (approval) and ask the organizers about translate-test and the submission format. After approval to run Kaggle: stage `index` (bge-m3, 394k docs, length 512), then `baseline` for the first honest full-corpus numbers (see cycles.md C0).

## Open questions and unverified items
- Submission file format and limits (the provisional JSONL in outputs/ is not a submission format); exact Recall@K / B-pref formulas and relevance definition (our reading is in `metrics.py`); whether translate-test violates rule 1 (translating claims to English then retrieving is probably allowed, mapping back to the original English claims is not: confirm with the organizers).
