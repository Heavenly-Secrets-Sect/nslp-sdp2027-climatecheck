#!/usr/bin/env python
"""Download the two public HF datasets into data/ (git-ignored). Needed on Kaggle; locally data/ already exists."""
from pathlib import Path

from huggingface_hub import snapshot_download

DATA = Path(__file__).resolve().parents[1] / "data"
for repo in ("rabuahmad/climatecheck-cl", "rabuahmad/climatecheck_publications_corpus"):
    target = DATA / repo.split("/")[1]
    if not any(target.glob("**/*.parquet")):
        snapshot_download(repo, repo_type="dataset", local_dir=target)
print("data ready")
