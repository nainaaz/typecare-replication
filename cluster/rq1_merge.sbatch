#!/bin/bash
# Runs after all 16 shard jobs succeed: merge, evaluate, compare with the authors' saved results.
#SBATCH --job-name=tc-merge
#SBATCH --partition=gtx
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
module purge
cd ~/TypeCare
source venv/bin/activate
export PATH="$HOME/TypeCare/venv/lib/python3.11/site-packages/nodejs_wheel/bin:$PATH"
export PYRIGHT_PYTHON_GLOBAL_NODE=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
{ pyright --version; python --version; pip list 2>/dev/null | grep -i -E "^(libcst|torch|transformers|numpy|scikit-learn) "; } > logs/versions.txt 2>&1
python -m analysis.run --evaluate > logs/eval_authors.txt 2>&1      # authors' file, before we overwrite it
python ~/merge_tiger.py 16 || exit 1
python -m analysis.run --evaluate > logs/eval_ours.txt 2>&1
diff logs/eval_authors.txt logs/eval_ours.txt > logs/diff.txt && echo "IDENTICAL to authors" | tee logs/diff.txt || echo "DIFFERENCES: see logs/diff.txt"
echo done > logs/DONE
