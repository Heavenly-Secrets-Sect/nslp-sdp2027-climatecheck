# nslp-sdp2027-climatecheck

System for **NSLP-SDP 2027 Shared Task: ClimateCheck**.

- Task page: https://nfdi4ds.github.io/nslp-sdp-2027/docs/climatecheck_shared_task.html
- Protocol, cycles and runs: see `PROTOCOL.md`, `cycles.md`, `runs.csv`
- Run on Kaggle: publish a release (pre-release = dry run only); see `kaggle-run.yml`

Task data is not in this repo. Download it from the task page into `data/` (git-ignored).

## Usage
```
pip install -r requirements.txt
python -m unittest discover -s tests          # metric and fold tests
python scripts/run_baseline.py --write-test   # BM25 + dense-on-pool, 5-fold x 3 seeds, ~6 min on an M4 Pro
```
Writes `outputs/` (git-ignored) and appends rows to `runs.csv`. Kaggle stages `index` and `baseline` (full corpus, bge-m3) are in `run_kaggle.sh`; they are not run yet.

## Results (C0, Task 1 normalised average, grouped 5-fold CV on train, 3 seeds; formulas unverified)
| System | AR | DE |
|---|---|---|
| BM25, full corpus, claim as-is | 0.002 | 0.001 |
| multilingual-e5-small, ~20.5k pool (optimistic) | 0.047 | 0.146 |
