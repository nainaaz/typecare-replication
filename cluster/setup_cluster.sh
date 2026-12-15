#!/bin/bash
# One-time setup of TypeCare on the COOK cluster.
# Run this INSIDE a Slurm session (not on the login node):
#   srun --partition=gtx --gres=gpu:1 --ntasks=1 --cpus-per-task=4 --mem=16G --time=02:00:00 --pty bash -l
#   bash ~/setup_cluster.sh 2>&1 | tee ~/setup_cluster.log
# (TypeCare itself does not use the GPU; the GPU request is only because the guide lists gtx/k80 queues.)
set -e
module purge 2>/dev/null || true

echo "== disk space / quota =="; df -h ~ | tail -1; quota -s 2>/dev/null || echo "(no quota command)"

cd ~
[ -d TypeCare ] || git clone https://github.com/kupl/TypeCare.git
[ -d TypeT5 ]   || git clone https://github.com/utopia-group/TypeT5.git

# user-space tools (no admin needed)
command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
[ -x "$HOME/.cargo/bin/rustc" ] || curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
. "$HOME/.cargo/env"

cd ~/TypeCare
mkdir -p logs
# TypeCare needs Python 3.11 (its networkx pin needs >=3.11); the cluster modules only have 3.10 and 3.13
[ -d venv ] || uv venv --python 3.11 venv
. venv/bin/activate

grep -v -E "^(torchaudio|torchvision|triton|torchelastic|cmake|ninja|lintrunner|python-etcd)" requirements.txt > ~/req_cluster.txt
uv pip install torch --index-url https://download.pytorch.org/whl/cpu || uv pip install torch
uv pip install -r ~/req_cluster.txt libcst==0.4.2 pyright
uv pip install --no-deps -e ~/TypeT5
uv pip install nodejs-wheel-binaries
export PATH="$HOME/TypeCare/venv/lib/python3.11/site-packages/nodejs_wheel/bin:$PATH"
export PYRIGHT_PYTHON_GLOBAL_NODE=1
pyright --version

# --- data: the authors' saved outputs (small) and the test projects (about 7GB download) ---
cd ~/TypeCare
extract() {  # extract a .tar.zst into the current folder
  tar -xf "$1" 2>/dev/null || python - "$1" <<'PY'
import sys, tarfile, zstandard
with open(sys.argv[1], 'rb') as f:
    with zstandard.ZstdDecompressor().stream_reader(f) as r:
        tarfile.open(fileobj=r, mode='r|').extractall('.')
PY
}
[ -f pre_computed.tar.zst ] || wget -q https://github.com/kupl/TypeCare/releases/download/v1.0.2/pre_computed.tar.zst
extract pre_computed.tar.zst && rm -f pre_computed.tar.zst
[ -d output_authors ] || cp -r output output_authors      # backup of the authors' results

if [ ! -f ManyTypes4Py/.extract_ok ]; then
  hf download --repo-type dataset marinelay/TypeCare-Datasets ManyTypes4Py.tar.zst --local-dir ~/typecare-dl
  extract ~/typecare-dl/ManyTypes4Py.tar.zst
  touch ManyTypes4Py/.extract_ok      # marks a complete unpack, so a rerun after an interruption redoes a partial one
  rm -rf ~/typecare-dl
fi

# --- use only the CPUs Slurm gave us (the code calls Pool() = every core on the node) ---
sed -i 's/Pool()/Pool(int(os.environ.get("SLURM_CPUS_PER_TASK", "4")))/' run/rerank.py pre_analysis/run.py

# --- warm-up: downloads the tokenizer once and checks everything works ---
python -m pre_analysis.run --tool=example
python -m analysis.run --tool=example
echo "SETUP OK"; df -h ~ | tail -1
