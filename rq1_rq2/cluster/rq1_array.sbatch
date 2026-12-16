#!/bin/bash
# RQ1 split into 16 small jobs (the gtx queue allows at most 2 hours per job).
# Submit:  cd ~/TypeCare && JOB=$(sbatch --parsable ~/rq1_array.sbatch) && sbatch --dependency=afterok:$JOB ~/rq1_merge.sbatch
#SBATCH --job-name=tc-rq1
#SBATCH --partition=gtx
#SBATCH --gres=gpu:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --array=0-15%4
#SBATCH --output=logs/%x-%A_%a.out
#SBATCH --error=logs/%x-%A_%a.err
# NOTE: TypeCare is CPU-only. If a CPU partition exists, switch to it and delete the --gres line.
module purge
cd ~/TypeCare
source venv/bin/activate
export PATH="$HOME/TypeCare/venv/lib/python3.11/site-packages/nodejs_wheel/bin:$PATH"
export PYRIGHT_PYTHON_GLOBAL_NODE=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=1
echo "Job $SLURM_JOB_ID task $SLURM_ARRAY_TASK_ID on $(hostname), CPUs: $SLURM_CPUS_PER_TASK"; date
python ~/shard_tiger.py $SLURM_ARRAY_TASK_ID 16
date
