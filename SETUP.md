# Setup: get the code and data, install, environments

This repository holds only what we wrote or changed (scripts, patches, small result files, instructions). It does not contain the authors' code or the data, which are large. Do the two steps below once, then follow the README of the RQ you want to reproduce (see the main `README.md`).

## Get the code and data

```bash
# 1. Authors' code, pinned to the release we used
git clone https://github.com/kupl/TypeCare.git ~/TypeCare
cd ~/TypeCare && git checkout v1.0.2

# 2. TypeT5 (imported by TypeCare)
git clone https://github.com/utopia-group/TypeT5.git ~/TypeT5

# 3. Authors' saved outputs (Tiger top-10 guesses, pyright results, pickles)
wget https://github.com/kupl/TypeCare/releases/download/v1.0.2/pre_computed.tar.zst
tar --zstd -xf pre_computed.tar.zst        # about 1.4 GB unpacked
cp -r output output_authors                # keep the authors' pickles for comparison

# 4. ManyTypes4Py dataset (7.2 GB) from Hugging Face: marinelay/TypeCare-Datasets
hf download marinelay/TypeCare-Datasets ManyTypes4Py.tar.zst --repo-type dataset --local-dir .
tar --zstd -xf ManyTypes4Py.tar.zst
```

Disk: about 25 GB. Delete the `.tar.zst` archives after unpacking.

## Install (Linux / cluster)

```bash
# Python 3.11 environment (TypeCare breaks on 3.13: libcst 0.4.2 does not build)
uv venv --python 3.11 venv && source venv/bin/activate
grep -v -E "^(torchaudio|torchvision|triton|torchelastic|cmake|ninja|lintrunner|python-etcd)" requirements.txt > /tmp/req.txt
uv pip install -r /tmp/req.txt libcst==0.4.2 pyright     # needs Rust (rustup) to build libcst
uv pip install --no-deps -e ~/TypeT5

# pyright's bundled node needs libatomic.so.1, missing on the cluster: use a self-contained node
uv pip install nodejs-wheel-binaries
export PATH="$VIRTUAL_ENV/lib/python3.11/site-packages/nodejs_wheel/bin:$PATH"
export PYRIGHT_PYTHON_GLOBAL_NODE=1
pyright --version

# After the first run has downloaded the tokenizer, work offline
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1

# Our one change for RQ1/RQ2 (cap the process pool at the CPUs Slurm gives us)
bash /path/to/this/repo/rq1_rq2/apply_patches.sh
```

`rq1_rq2/cluster/setup_cluster.sh` automates all of this inside an `srun` session.

## Environment we used

| | RQ1/RQ2 (`rq1_rq2/`) | RQ3/RQ4 (`rq3_rq4/`) | RQ5 (`rq5/`) | RQ6 (`rq6/`) |
|---|---|---|---|---|
| Machine | COOK, Slurm `gtx`, 4 CPUs per job | COOK, 4 CPUs per job | COOK, 8 CPUs, 1 GPU per run | Google Colab (COOK was down) |
| Python | 3.11.13 | 3.11.13 | 3.13 | see `rq6/README.md` (the notebook builds a Python 3.10 environment) |
| pyright | 1.1.414 | 1.1.390 (the version in the authors' saved outputs) and 1.1.414 | 1.1.414 | not used (mypy); comparison numbers come from RQ1 |
| Other | libcst 0.4.2, numpy 1.26.4, scikit-learn 1.6.1 | libcst 0.4.2, numpy 1.26.4, scikit-learn 1.6.1 | libcst 1.9.0, numpy 2.5.5, scikit-learn 1.7.2 | see `rq6/README.md` |

Each RQ compares runs made in the same environment. Numbers differ slightly between environments (for example, full TypeCare gets 80.3% top-1 in RQ1 and RQ3/RQ4 and 79.4% in RQ5), so do not mix them across RQs without saying so.

## Known issues and lessons

- The authors' repository does not pin package versions; mismatched `tokenizers`, `huggingface_hub` and `scikit-learn` break it (`scikit-learn==1.6.1` is required for the trained models).
- Outputs are Python pickles that only load with matching code and Python version.
- The pyright step cannot resume if interrupted; RQ5 made it skip finished files.
- The result path is fixed in `config.py`; concurrent runs overwrite each other unless the path includes the setting (RQ5 changed this).
- The released ManyTypes4Py contains 289 leftover `<file>_<k>.py` copies from earlier TypeCare runs that later runs read as project context; removing them lowers full TypeCare from 80.3% to 79.4% top-1 (`rq3_rq4/README.md`).
- The pipeline is not perfectly deterministic (small run-to-run changes, see above).
- The paper is internally inconsistent in two places (Tiger+TypeCare top-1 is 75.8% in the introduction and 78.1% in Table 3; the biggest gain is 40.1% vs 41.2%). We compare against Table 3.
