#!/usr/bin/env bash
# One Kaggle session. Contract: resume-safe, exactly one zip in $CI_OUTPUT_DIR, non-zero exit on failure.
# Launcher clones the repo into /kaggle/temp/repo; nothing is installed yet.
# Stages: smoke | index (full-corpus bge-m3 shards) | baseline (full-corpus dense Task 1 numbers).
# Resume: set RESUME_ZIP to the zip of an earlier session; its shards are unpacked and not recomputed.
set -euo pipefail
SESSION="${1:?session}"
STAGE="${STAGE:-smoke}"
OUT="${CI_OUTPUT_DIR:-/kaggle/working}"
WORK="${CI_WORK_DIR:-/kaggle/temp/work}"
REPO="$(cd "$(dirname "$0")" && pwd)"
MODEL="${MODEL:-BAAI/bge-m3}"
MAXLEN="${MAXLEN:-512}"
mkdir -p "$OUT" "$WORK"
cd "$REPO"

nvidia-smi -L | grep -q GPU || { echo "no GPU" >&2; exit 2; }

setup() {
  pip install -q -r requirements.txt
  python scripts/fetch_data.py
  [ -z "${RESUME_ZIP:-}" ] || unzip -qn "$RESUME_ZIP" -d "$WORK"
}

index() { python scripts/index_corpus.py --model "$MODEL" --max-len "$MAXLEN" --out "$WORK/shards"; }

case "$STAGE" in
  smoke)
    nvidia-smi > "$WORK/gpu.txt"
    echo "session=$SESSION stage=$STAGE sha=${CI_SHA:-unknown}" > "$WORK/info.txt"
    ;;
  index)   # ~1-1.5 GPU-h on a T4 for 394k docs at length 512 (estimate, unmeasured)
    setup
    index
    ;;
  baseline)
    setup
    index    # no-op when all shards are present
    python scripts/kaggle_baseline.py --shards "$WORK/shards" --out "$WORK/results"
    mv "$WORK/shards" "$WORK/../shards_$SESSION"   # keep the one zip small: results only
    ;;
  *)
    echo "unknown STAGE=$STAGE" >&2; exit 3 ;;
esac

( cd "$WORK" && zip -qr "$OUT/${STAGE}_s${SESSION}.zip" . )
ls -l "$OUT"
