"""Create a private, hard-linked ManyTypes4Py work tree for one SLURM job.

usage: python make_worktree.py <src ManyTypes4Py dir> <dst ManyTypes4Py dir> <released|clean> <stray tsv>

Only the files TypeCare/pyright read are linked: *.py, *.pyi, py.typed,
pyproject.toml, pyrightconfig.json (ProjectUsageInfos globs **/*.py; pyright
resolves imports from .py/.pyi and reads only those config files). Hard links
cost no space and the pristine tree is never written:
  * TypeCare only creates new files (<file>_<k>.py, <file>.py.bak) or renames
    over the target, which replaces the directory entry, not the shared inode;
  * the 287 stray <file>_<k>.py copies, which TypeCare *would* open for writing,
    are materialised as real copies (released) or omitted (clean).
"""
import os
import shutil
import sys
import time

KEEP_SUFFIX = (".py", ".pyi")
KEEP_NAMES = {"py.typed", "pyproject.toml", "pyrightconfig.json"}


def main():
    src, dst, tree, stray_tsv = sys.argv[1:5]
    assert tree in ("released", "clean")
    stray = set()
    with open(stray_tsv) as f:
        for line in f:
            if line.strip():
                # paths in the tsv are relative to the TypeCare repo: ManyTypes4Py/repos/...
                stray.add(os.path.normpath(line.split("\t")[0]).split("ManyTypes4Py/", 1)[1])
    t0 = time.time()
    n_link = n_copy = n_skip = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
        rel_root = os.path.relpath(root, src)
        made = False
        for fn in files:
            if not (fn.endswith(KEEP_SUFFIX) or fn in KEEP_NAMES):
                continue
            rel = os.path.normpath(os.path.join(rel_root, fn))
            if not made:
                os.makedirs(os.path.join(dst, rel_root), exist_ok=True)
                made = True
            s, d = os.path.join(src, rel), os.path.join(dst, rel)
            if rel in stray:
                if tree == "clean":
                    n_skip += 1
                    continue
                shutil.copy2(s, d)
                n_copy += 1
            else:
                os.link(s, d)
                n_link += 1
    print(f"worktree {tree}: linked={n_link} copied(stray)={n_copy} omitted(stray)={n_skip} "
          f"in {time.time() - t0:.0f}s", flush=True)
    expected = len(stray)
    assert (n_copy if tree == "released" else n_skip) == expected, f"expected {expected} stray files"


if __name__ == "__main__":
    main()
