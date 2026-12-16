# RQ6: Does TypeCare still help with mypy instead of pyright? (owner: Niharika Elangovan)

TypeCare uses pyright's error counts to reorder Tiger's guesses: each candidate type is inserted into the code, pyright is run, and candidates that cause more new errors move down. RQ6 replaces pyright with mypy and measures how much TypeCare still improves on Tiger alone. Only the checker changes: Tiger's saved top-10 guesses, the dataset and TypeCare's scoring stay the same.

Main result: mypy still helps, but about half as much as pyright. Top-1 goes from 67.8% (Tiger alone) to 74.3% with mypy (+6.5 points), against 80.3% with our pyright rerun (+12.5 points) and 78.1% in the paper (+10.3 points). The gap is similar at top-3 and top-5.

Metric	Tiger alone	+ TypeCare (pyright, paper)	+ TypeCare (pyright, our rerun)	+ TypeCare (mypy)
Top-1	67.8	78.1	80.3	74.3
Top-3	78.0	83.7	85.7	82.2
Top-5	80.2	85.0	87.4	83.8
What is in this folder
Path	What it is
<rq6.patch>	All our changes to the authors' code <applies cleanly to v1.0.2?>
<converter file>	Turns mypy's output into pyright's format and maps mypy error codes onto pyright's
<slurm/…sbatch>	<the job script(s) used for the mypy run>
<scripts/…>	<any script that makes the results table>
<results/>	<result files: CSVs, log summaries>
Environment
	
Machine	UMass COOK cluster, Slurm, gtx partition. <resources per job and run time>
Python	<version, e.g. 3.11.13 as in the RQ1 rerun>
mypy	<version>
pyright	1.1.414 (for the comparison run, from RQ1)
Authors' code	kupl/TypeCare commit 22199f8 (= v1.0.2 plus two README-only commits)

The pyright numbers we compare with come from the RQ1 rerun. <Say whether the mypy run used the same environment as RQ1; if not, list what differs, as the RQ5 README does.>

Install (the RQ6 environment)

Set up the authors' code and data as in the top-level README ("Get the code and data", "Install"), then:

# on COOK
pip install mypy==<version>
What the patch changes
File	Change
<file 1>	First pyright call replaced with mypy
<file 2>	Second pyright call replaced with mypy
<converter file> (new)	Converts mypy's output into pyright's format and maps mypy error codes onto pyright's, so the rest of TypeCare, including its error-counting score, runs unchanged

<If the patch adds a switch between pyright and mypy (an option or environment variable), describe it here, e.g. "With it unset, TypeCare behaves like the authors' code.">

Reproduce

Assumes the authors' code and data are set up in ~/TypeCare and this repo is cloned to ~/typecare-replication.

cd ~/TypeCare
git apply ~/typecare-replication/rq6/<rq6.patch>
mkdir -p logs output

# 1. Sanity check: the README example. The correct type should move from 3rd to 1st.
<command>

# 2. The full mypy run on all 2,687 problems
sbatch ~/typecare-replication/rq6/<slurm script>

Each job runs exactly:

<command, e.g. python -m analysis.run --tool=tiger with mypy enabled>

Where results go: <output .pkl and log paths>

# 3. Results table
<command>
How each report table is made
In the RQ6 report	Made by	File in results/
Table 1: top-1/3/5 for Tiger, pyright (paper and rerun) and mypy	<script or log summary>	<file>

Statistics. Top-k accuracy follows TypeCare's own evaluation, exact match: a problem is correct at k if one of its first k answers is right, and every problem counts in the denominator. Gain = after% − before%, in percentage points.

# Limitations
Some pyright checks have no mypy equivalent, so some wrong guesses cause no mypy error.
mypy reports only a line and column, not exact error ranges.
mypy is more lenient by default.
The error-code mapping is our own code; a different mapping could change the results.
One model (Tiger) and one benchmark (ManyTypes4Py).
