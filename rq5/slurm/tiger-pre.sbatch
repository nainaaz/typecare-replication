#!/bin/bash
#SBATCH --job-name=tc-pre
#SBATCH --partition=gtx
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=11
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --array=0-3
#SBATCH --output=logs/%x-%A_%a.out
#SBATCH --error=logs/%x-%A_%a.err
set -e
cd "$SLURM_SUBMIT_DIR"
module load llm-r580/2026.09
export PYTHONPATH="$SLURM_SUBMIT_DIR/TypeT5/src:/nfs/cook-home/aparajitade/typecare-packages:$PYTHONPATH"
export PATH="/nfs/cook-home/aparajitade/typecare-packages/bin:$PATH"
export PYTHONUNBUFFERED=1
echo "python: $(which python)  pyright: $(which pyright)"
python -c "import typet5, libcst, hityper; print('imports OK')"
export SHARD_COUNT=4 SHARD_INDEX=$SLURM_ARRAY_TASK_ID
python -m pre_analysis.run --tool=tiger
