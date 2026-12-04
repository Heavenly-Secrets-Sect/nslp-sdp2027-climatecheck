# Data: ClimateCheck 2027

> Checked 2026-12-04 via the Hugging Face API and the public Codabench API. "Published" means publicly downloadable now; "N/A" means not released (yet). Nothing is downloaded into this repo (`data/` is gitignored; licenses below).

## Task data
| Item | Status | Source | Size / rows | License |
|---|---|---|---|---|
| Claims, train (AR) | Published | HF `rabuahmad/climatecheck-cl`, `data/ar/train.parquet` | 3,023 claim-abstract pairs (780 claims) | CC BY-NC 4.0 |
| Claims, train (DE) | Published | HF `rabuahmad/climatecheck-cl`, `data/de/train.parquet` | 3,023 pairs (780 claims) | CC BY-NC 4.0 |
| Claims, test (AR) | Published (claims only) | HF `rabuahmad/climatecheck-cl`, `data/ar/test.parquet` | 176 claims | CC BY-NC 4.0 |
| Claims, test (DE) | Published (claims only) | HF `rabuahmad/climatecheck-cl`, `data/de/test.parquet` | 176 claims | CC BY-NC 4.0 |
| Test gold (abstract ids + labels) | N/A | hidden; scored on Codabench (task page: 1,904 test pairs) | - | - |
| Official dev split | N/A | does not exist; use grouped CV on train | - | - |
| Publications corpus | Published | HF `rabuahmad/climatecheck_publications_corpus` (one parquet, ~0.9 GB) | 394,269 English abstracts | Apache 2.0 |

- `climatecheck-cl` last modified 2026-11-27; corpus last modified 2025-03-19 (same corpus as earlier editions).
- Total rows in `climatecheck-cl`: 6,398 (AR and DE share claim ids, abstracts and labels).

## Platform
| Item | Status | Detail |
|---|---|---|
| Codabench 18711 | Published | "ClimateCheck@NSLP-SDP 2027"; registration NOT auto-approved (organizer approval) |
| Testing phase | Open | 2026-11-24 00:00 UTC → 2027-01-04 00:00 UTC (= 04/01 07:00 GMT+7) |
| Submission format and limits | N/A (to us) | visible only after registration approval |
| Official scorer / metric formulas | N/A | not published on the task page |

## Related resources (prior editions; use with care)
| Item | Status | Note |
|---|---|---|
| ClimateCheck English data (2025/2026) | Published (earlier editions) | Do NOT use: its train claims are the English originals of these 780 claims (rule 1 forbids mapping back to English claims) |
| Pretrained models (bge-m3, bge-reranker-v2-m3, multilingual-e5, Qwen3-Embedding) | Published | Open models on HF; external models are allowed |

## Collection steps (when approved)
1. `python scripts/fetch_data.py` (existing script) to pull both HF datasets into `data/`.
2. Record the dataset revision hash in `runs.csv` (`data_hash`).
3. Never commit data files; never use test claims for tuning.
