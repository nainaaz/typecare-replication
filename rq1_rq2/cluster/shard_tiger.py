"""Run TypeCare on ONE shard of the Tiger problems (shards are whole projects, so jobs never touch the same files).
Usage:  python ~/shard_tiger.py SHARD_INDEX NUM_SHARDS
"""
import os, sys, pickle, time
from collections import defaultdict

def assign_shards(repo_sizes, n):
    """Greedy balanced split: biggest projects first, each goes to the currently lightest shard. Deterministic."""
    load = [0] * n
    owner = {}
    for repo, size in sorted(repo_sizes.items(), key=lambda kv: (-kv[1], kv[0])):
        k = min(range(n), key=lambda i: (load[i], i))
        owner[repo] = k
        load[k] += size
    return owner, load

if __name__ == "__main__":
    shard, n = int(sys.argv[1]), int(sys.argv[2])
    root = os.path.expanduser("~/TypeCare")
    os.chdir(root); sys.path.insert(0, root)
    from analysis.run import TigerAnalysis
    a = TigerAnalysis()
    problems = a.problem_list.get_problem_list()
    sizes = defaultdict(int)
    for p in problems:
        sizes[p.repo_name] += 1
    owner, load = assign_shards(sizes, n)
    a.problem_list.problem_list = [p for p in problems if owner[p.repo_name] == shard]
    print(f"shard {shard}/{n}: {len(a.problem_list.problem_list)} of {len(problems)} problems (all shards: {load})", flush=True)
    t = time.time()
    a.get_after_solutions()
    os.makedirs("output", exist_ok=True)
    with open(f"output/tiger_shard{shard}.pkl", "wb") as f:
        pickle.dump(a, f)
    print(f"shard {shard} done in {time.time()-t:.0f}s", flush=True)
