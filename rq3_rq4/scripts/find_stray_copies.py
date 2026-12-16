"""Scan the whole ManyTypes4Py tree for <name>_<k>.py / <name>_removed.py files that differ
from <name>.py ONLY in parameter/return annotations (annotation-stripped AST equality).
usage: python find_stray_copies.py <ManyTypes4Py dir> <out.tsv>"""
import ast, os, re, sys
from concurrent.futures import ProcessPoolExecutor
PAT = re.compile(r"^(.*)_(\d|removed)\.py$")
def strip(src):
    t = ast.parse(src)
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): n.returns = None
        if isinstance(n, ast.arg): n.annotation = None
    return ast.dump(t)
def check(pair):
    orig, cand = pair
    try:
        return cand, "annotation_only" if strip(open(orig, errors="replace").read()) == strip(open(cand, errors="replace").read()) else "other_diff"
    except (SyntaxError, ValueError, RecursionError):
        return cand, "parse_error"
root, out = sys.argv[1], sys.argv[2]
pairs = []
for d, _, files in os.walk(root):
    fs = set(files)
    for f in files:
        m = PAT.match(f)
        if m and m.group(1) + ".py" in fs:
            pairs.append((os.path.join(d, m.group(1) + ".py"), os.path.join(d, f)))
with ProcessPoolExecutor(int(os.environ.get("SLURM_CPUS_PER_TASK", "4"))) as ex:
    res = sorted(ex.map(check, pairs, chunksize=64))
base = os.path.dirname(os.path.abspath(root))
with open(out, "w") as f:
    for cand, kind in res:
        f.write(f"{os.path.relpath(cand, base)}\t{kind}\n")
from collections import Counter
print("candidate-like pairs:", len(pairs), Counter(k for _, k in res))
