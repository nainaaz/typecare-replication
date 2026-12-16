#!/bin/bash
#SBATCH --job-name=tc-exp
#SBATCH --partition=gtx
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x-%A_%a.out
# Usage (from ~/TypeCare):  sbatch --array=0-10 typecare-experiments/slurm/run_config.sbatch
#   env: TREE=released|clean   SHARDS=3 SHARD=0..2   LIMIT=50
#   optional: LIMIT=50 sbatch --array=0 ...   (smoke test on first 50 problems)
# GPU requested only because gtx is a GPU partition; TypeCare is CPU-only.
set -euo pipefail
REPO="$HOME/TypeCare"; cd "$REPO"
source "$HOME/typecare-env/bin/activate"
if [ -f "$HOME/.cargo/env" ]; then source "$HOME/.cargo/env"; fi
export TYPECARE_HOME="$REPO" PYRIGHT_PYTHON_IGNORE_WARNINGS=1 HF_HUB_OFFLINE=1
export TYPECARE_WORKERS="${SLURM_CPUS_PER_TASK:-4}"
[ -f typecare-experiments/environment/pyright_env.sh ] && source typecare-experiments/environment/pyright_env.sh

LINE=$(grep -v '^#' typecare-experiments/slurm/configs.tsv | awk -F'\t' -v i="$SLURM_ARRAY_TASK_ID" '$1==i')
NAME=$(cut -f2 <<<"$LINE"); ARGS=$(cut -f3 <<<"$LINE"); XENV=$(cut -f4 <<<"$LINE")
[ -n "$NAME" ] || { echo "no config for index $SLURM_ARRAY_TASK_ID"; exit 1; }
[ "$XENV" != "-" ] && export $XENV
if [ "${TREE:-released}" = clean ]; then SUFFIX=_clean; else SUFFIX=""; fi
SUFFIX="${SUFFIX}${LIMIT:+_limit$LIMIT}"
# Optional sharding (independent problem slices; merged by scripts/merge_shards.py)
SHARD_ARGS=""
if [ -n "${SHARDS:-}" ]; then
  NPROB=$(python -c "import json;print(len(json.load(open('prediction/Tiger/transformed_result.json'))))")
  PER=$(( (NPROB + SHARDS - 1) / SHARDS ))
  SHARD_ARGS="--offset $(( SHARD * PER )) --limit $PER"
  SUFFIX="${SUFFIX}_shard${SHARD}of${SHARDS}"
fi
OUT="$REPO/typecare-experiments/results/runs/${NAME}${SUFFIX}"
[ -e "$OUT/summary.json" ] && { echo "refusing to overwrite $OUT"; exit 1; }
mkdir -p "$OUT"

# Private per-job dataset tree = hard-link farm of the pristine extraction (same NFS
# filesystem, ~no extra space; /tmp on COOK is RAM-backed tmpfs, too small for 11x18 GB).
# TypeCare only ever *creates* files (<file>_<k>.py, .bak) or renames over the target,
# never writes into an existing inode -- except <file>_<k>.py names that already exist as
# stray copies in the released dataset, so those are de-linked (real copies) first.
# TREE=released (default): dataset exactly as distributed, stray copies included
# TREE=clean            : the 287 annotation-only stray candidate copies removed
TREE="${TREE:-released}"
case "$TREE" in released|clean) ;; *) echo "bad TREE=$TREE"; exit 1;; esac
export TYPECARE_TREE="$TREE"
WORK="$HOME/tc_work/${SLURM_ARRAY_JOB_ID:-$SLURM_JOB_ID}_${SLURM_ARRAY_TASK_ID:-0}"
mkdir -p "$WORK"
trap 'rm -rf "${WORK:?}"' EXIT
t0=$(date +%s)
python typecare-experiments/scripts/make_worktree.py "$REPO/ManyTypes4Py" "$WORK/ManyTypes4Py" "$TREE" typecare-experiments/environment/stray_candidate_copies.tsv
echo "work tree ($TREE) ready in $(( $(date +%s) - t0 ))s"
export TYPECARE_MT4PY_REPOS="$WORK/ManyTypes4Py/repos"
echo "config=$NAME tree=$TREE args=[$ARGS] env=[$XENV] node=$(hostname) work=$WORK"
pyright --version | head -1

T0=$SECONDS
python -m analysis.run --tool=tiger $ARGS --output-dir "$OUT" ${LIMIT:+--limit $LIMIT} $SHARD_ARGS \
  > "$OUT/stdout.log" 2> "$OUT/stderr.log"
echo "analysis wall time: $(( SECONDS - T0 ))s"
tail -25 "$OUT/stdout.log"
# stray-copy check: the private tree must contain no leftover <file>_<k>.py
find "$WORK/ManyTypes4Py/repos" -name '*_[0-9].py' -newer "$OUT/stdout.log" -o -name '*.py.bak' | head > "$OUT/stray_candidate_copies.txt" || true
echo "stray copies left behind: $(wc -l < "$OUT/stray_candidate_copies.txt")"
