# STATUS: nslp-sdp2027-climatecheck
Last updated: 2026-12-02. Update this file at the end of every working session.

## Task
- NSLP-SDP 2027 ClimateCheck: https://nfdi4ds.github.io/nslp-sdp-2027/docs/climatecheck_shared_task.html
- Platform: Not published
- Data: German and Arabic claims retrieving evidence from English environmental-science abstracts; the page gives no release date (do not assume 1 Dec).
- Metric: Not stated (ClimateCheck 2026 used Recall@5, Bpref, F1).
- Rules: Not stated.
- Dates: System 4 Jan 2027; paper 11 Jan (assumed same as other NSLP tasks, unverified for this task).

## Current state
- Phase: Khởi động (not started)
- Not started; waiting for the organizers to publish details.
- Numbers: 2025 winner: BM25 + BGE rerankers; 2026 baseline 0.431.

## Next step
- Check the page for data and timeline; plan: multilingual dense retrieval (bge-m3) + translate-test + reranker.

## Open questions and unverified items
- Everything except the task description.
