#!/bin/bash
#SBATCH --job-name=tc-setup
#SBATCH --partition=gtx
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x-%j.out
# One-time environment + data setup for TypeCare on COOK.
# Submit from ~/TypeCare:  mkdir -p logs && sbatch typecare-experiments/setup/setup_cook.sbatch
# (A GPU is requested only because gtx is a GPU partition; nothing here uses it.)
set -euo pipefail
REPO="$HOME/TypeCare"
ENV="$HOME/typecare-env"
cd "$REPO"
echo "== host $(hostname)  start $(date)"
nvidia-smi -L || true

STEP() { echo; echo "== [$(date +%T)] $*"; }

STEP "network check from compute node"
curl -sI --max-time 10 https://pypi.org/simple/ | head -1 || echo "NO PYPI"
curl -sI --max-time 10 https://huggingface.co | head -1 || echo "NO HF"

STEP "python 3.11 venv"
[ -d "$ENV" ] || /usr/bin/python3.11 -m venv "$ENV"
source "$ENV/bin/activate"
python --version
pip install -q --upgrade pip wheel setuptools

STEP "rust toolchain (user-local, for libcst==0.4.2 sdist)"
if ! command -v cargo >/dev/null && [ ! -x "$HOME/.cargo/bin/cargo" ]; then
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --no-modify-path
fi
source "$HOME/.cargo/env"
rustc --version; cargo --version

STEP "pip install (CPU torch + pinned requirements)"
pip install -q torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
pip install -q -r typecare-experiments/environment/requirements-cpu.txt
# (1st attempt used --no-build-isolation: setuptools_scm was then missing and pip
#  saw version 0.0.0. Let pip install libcst's declared build deps itself.)
if CARGO_BUILD_JOBS=${SLURM_CPUS_PER_TASK:-4} pip install -q libcst==0.4.2; then
  echo "libcst 0.4.2 built from sdist with user-local rust"
else
  echo "!! libcst 0.4.2 build failed -> FALLBACK libcst==0.4.9 (first release with cp311 wheels; same API)"
  pip install -q libcst==0.4.9
fi
python -c "import libcst, importlib.metadata as m; print('libcst', m.version('libcst'))"
[ -d "$HOME/deps/TypeT5" ] || git clone -q https://github.com/utopia-group/TypeT5.git "$HOME/deps/TypeT5"
git -C "$HOME/deps/TypeT5" rev-parse HEAD
pip install -q -e "$HOME/deps/TypeT5"

STEP "pyright 1.1.390 (authors' version) + node runtime"
pip install -q pyright==1.1.390 nodejs-wheel-binaries
export PYRIGHT_PYTHON_IGNORE_WARNINGS=1
echo "-- try 1: default pyright node handling"
if pyright --version; then echo "pyright OK without workaround"; else
  echo "-- try 2: PYRIGHT_PYTHON_GLOBAL_NODE=1 with nodejs-wheel-binaries"
  export PYRIGHT_PYTHON_GLOBAL_NODE=1
  export PATH="$(python -c 'import nodejs_wheel, os; print(os.path.dirname(nodejs_wheel.__file__))')/bin:$PATH" || true
  pyright --version
fi
echo "node used: $(command -v node || echo bundled)"; ldconfig -p | grep -c libatomic || echo "libatomic not in ld cache"

STEP "pre-computed outputs (authors' release v1.0.2)"
if [ ! -f output/tiger_result.pkl ]; then
  curl -sL -o "$HOME/pre_computed.tar.zst" https://github.com/kupl/TypeCare/releases/download/v1.0.2/pre_computed.tar.zst
  sha256sum "$HOME/pre_computed.tar.zst"
  tar -I "zstd -T${SLURM_CPUS_PER_TASK:-4}" -xf "$HOME/pre_computed.tar.zst"
fi
du -sh data output prediction

STEP "ManyTypes4Py repos (HF marinelay/TypeCare-Datasets, 7.2 GB)"
if [ ! -d ManyTypes4Py/repos ]; then
  curl -sL -o "$HOME/ManyTypes4Py.tar.zst" \
    https://huggingface.co/datasets/marinelay/TypeCare-Datasets/resolve/main/ManyTypes4Py.tar.zst
  ls -la "$HOME/ManyTypes4Py.tar.zst"
  tar -I "zstd -T${SLURM_CPUS_PER_TASK:-4}" -xf "$HOME/ManyTypes4Py.tar.zst"
fi
du -sh ManyTypes4Py
# fingerprint of the pristine tree (used to detect stray <file>_<k>.py copies later)
find ManyTypes4Py/repos -type f -name '*.py' | LC_ALL=C sort > typecare-experiments/environment/mt4py_pristine_pyfiles.txt
wc -l typecare-experiments/environment/mt4py_pristine_pyfiles.txt

STEP "smoke: official evaluate on authors' outputs"
export TYPECARE_HOME="$REPO"
python -m analysis.run --evaluate > typecare-experiments/results/baseline/cook_authors_precomputed_evaluate.txt
head -12 typecare-experiments/results/baseline/cook_authors_precomputed_evaluate.txt

STEP "freeze environment"
pip freeze > typecare-experiments/environment/cook_pip_freeze.txt
{ python --version; pyright --version; rustc --version; uname -a; } > typecare-experiments/environment/cook_versions.txt 2>&1
echo "== done $(date)"
