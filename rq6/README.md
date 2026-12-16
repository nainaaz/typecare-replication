# RQ6: Does TypeCare still help with mypy instead of pyright?

# Owner: Niharika Elangovan

TypeCare uses pyright's error counts to reorder Tiger's guesses. It inserts each candidate type into the code, runs pyright, and moves down the candidates that cause more new errors. RQ6 replaces pyright with mypy and measures how much TypeCare still improves on Tiger alone. Only the checker changes. Tiger's saved top-10 guesses, the dataset and TypeCare's scoring stay the same.

Main result: mypy still helps, but only about half as much as pyright. Top-1 goes from 67.8% with Tiger alone to 74.3% with mypy (+6.5 points). Our pyright rerun reaches 80.3% (+12.5 points), and the paper reports 78.1% (+10.3 points). mypy keeps about half of the gain at every cutoff (+4.2 of +7.7 at top-3, +3.6 of +7.2 at top-5).

Metric	Tiger alone	+ TypeCare (pyright, paper)	+ TypeCare (pyright, our rerun)	+ TypeCare (mypy)
Top-1	67.8	78.1	80.3	74.3
Top-3	78.0	83.7	85.7	82.2
Top-5	80.2	85.0	87.4	83.8
What is in this folder
Path	What it is
project code.ipynb	The whole RQ6 experiment in one Google Colab notebook: setup, the mypy converter, the full run and the results table
Why Colab and not COOK

The COOK cluster was down when RQ6 had to be run, so the mypy run was done in Google Colab instead. The other RQs ran on COOK.

# Environment
	
Machine	Google Colab (standard runtime)
Python	3.10 for the TypeCare run (the notebook builds a Python 3.10 environment with uv; Colab's own Python is 3.12)
mypy	Installed with pip in the notebook's setup cell (run !mypy --version to see the exact version)
pyright	1.1.414 (comparison numbers only, from the RQ1 rerun on COOK)
Authors' code	kupl/TypeCare commit 22199f8 (= v1.0.2 plus two README-only commits)

The pyright numbers we compare against come from the RQ1 rerun on COOK, so the two runs used different machines and Python environments. Only the checker step affects the scores, and Tiger's saved guesses are identical in both runs. For scale: a clean copy of the dataset (without 289 leftover files) changes full TypeCare by about 0.9 points (see `rq3_rq4/README.md`), much less than the 6-point gap between mypy and pyright.

# Install

You don't install anything locally. The notebook's first cells do the setup:

Clone the authors' code (kupl/TypeCare at commit 22199f8).
Install the dependencies, including mypy.
Download the data (the same data as in the top-level README, "Get the code and data").
What the notebook changes in TypeCare
Part	Change
First pyright call	Replaced with mypy
Second pyright call	Replaced with mypy
Converter (new)	Turns mypy's output into pyright's format and maps mypy error codes onto pyright's, so the rest of TypeCare, including its error-counting score, runs unchanged
Reproduce
Open project code.ipynb on GitHub and click the Open in Colab badge at the top of the notebook.
Choose Runtime → Run all.
Sanity check: the notebook first runs the README example. The correct type should move from 3rd to 1st.
Full run: the notebook then runs mypy-based TypeCare on all 2,687 problems.
Results table: the last cell (`analysis.run --tool=tiger`) prints TypeCare's top-1/3/5 tables; the mypy column of Table 1 comes from that output. The saved notebook does not keep cell outputs, so run it to regenerate them.

Colab deletes its files when the session ends or the runtime resets, so run the whole notebook in one session.

# How each report table is made
In the RQ6 report	Made by
Table 1: top-1/3/5 for Tiger, pyright (paper and rerun) and mypy	The last cells of project code.ipynb. The pyright-rerun numbers come from RQ1.

Statistics: top-k accuracy follows TypeCare's own evaluation, which uses exact match. A problem counts as correct at k if one of its first k answers is right, and every problem counts in the denominator. Gain = after% − before%, in percentage points.

# Limitations
Some pyright checks have no mypy equivalent, so some wrong guesses cause no mypy error.
mypy reports only a line and column, not exact error ranges.
mypy is more lenient by default.
The error-code mapping is our own code. A different mapping could change the results.
The mypy run was in Colab and the pyright run was on COOK, so the environments differ.
One model (Tiger) and one benchmark (ManyTypes4Py).
