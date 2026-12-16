#!/bin/bash
#SBATCH --job-name=rq5
#SBATCH --partition=gtx
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=03:30:00
#SBATCH --dependency=singleton
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
set -e
cd "$SLURM_SUBMIT_DIR"
module load llm-r580/2026.09
export PYTHONPATH="$SLURM_SUBMIT_DIR/TypeT5/src:/nfs/cook-home/aparajitade/typecare-packages:$PYTHONPATH"
export PATH="/nfs/cook-home/aparajitade/typecare-packages/bin:$PATH"
export PYTHONUNBUFFERED=1
export TYPECARE_HIDE_PERCENT=$1 TYPECARE_HIDE_SEED=$2
out="output/tiger_result_hide${1}_seed${2}.pkl"
if [ -f "$out" ]; then echo "skip $out (already done)"; exit 0; fi
echo "=== hide=$1 seed=$2 $(date) ==="
python -m analysis.run --tool=tiger > "logs/rq5_hide${1}_seed${2}.txt" 2>&1
echo "=== finished $(date) ==="
