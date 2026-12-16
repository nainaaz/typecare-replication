#!/usr/bin/env bash
# Run inside the authors' TypeCare checkout (kupl/TypeCare @ v1.0.2).
# Change 1 (RQ1/RQ2 runs): cap the process pool at the CPUs Slurm gave us.
# The authors' code calls Pool() with no limit, which grabs every core on a shared node.
set -e
sed -i 's/Pool()/Pool(int(os.environ.get("SLURM_CPUS_PER_TASK", "4")))/' run/rerank.py pre_analysis/run.py
echo "patched Pool() in run/rerank.py and pre_analysis/run.py"
# RQ3-RQ6 changes live in their own patch files: see rq3_rq4/rq3_rq4.patch, rq5/rq5.patch and rq6/README.md.
