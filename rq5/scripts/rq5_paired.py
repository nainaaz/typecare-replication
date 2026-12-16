"""RQ5 Table 2: problem-by-problem top-1 changes vs. the full-label run (exact McNemar tests)
and how many top-1 answers come from candidates TypeCare added (not in Tiger top 10).
Run like rq5_results.py, from the folder that holds output/ (on the Mac: python run_local.py rq5_paired.py)."""
import sys, pathlib, pickle, math, re
from collections import Counter
sys.modules.setdefault("pathlib._local", pathlib)
import __main__, analysis.run as R
for n,o in vars(R).items():
    if isinstance(o,type) and not hasattr(__main__,n): setattr(__main__,n,o)
def grp(p): return ("Elem" if p.generic is False else "Param") if p.cat=="builtins" else "User"
runs={}
for f in sorted(pathlib.Path("output").glob("*.pkl")):
    h,s=map(int,re.findall(r"\d+",f.name)[-2:])
    ps=pickle.load(open(f,"rb")).problem_list.get_problem_list()
    runs[(h,s)]={(p.repo_name,p.file_path,p.target,tuple(p.params)):p for p in ps}
def top1(p): return bool(p.after_solutions) and p.after_solutions[0] in p.correct_num_list
def newcand(p): return top1(p) and p.after_solutions[0]>=10
def mcnemar(b,c):
    n=b+c; k=min(b,c)
    if n==0: return 1.0
    return min(1.0, 2*sum(math.comb(n,i) for i in range(k+1))/2**n)
base=runs[(0,0)]
print("max preds len", max(len(p.preds) for p in base.values()))
for key in sorted(runs):
    if key==(0,0): continue
    r=runs[key]; b=c=0; gb=Counter(); gc=Counter()
    for k,p0 in base.items():
        a0,a1=top1(p0),top1(r[k])
        if a0 and not a1: b+=1; gb[grp(p0)]+=1
        if a1 and not a0: c+=1; gc[grp(p0)]+=1
    print(f"hide{key[0]} s{key[1]}: lost {b} {dict(gb)} gained {c} {dict(gc)} net {c-b:+d} p={mcnemar(b,c):.2g}")
for key in sorted(runs):
    r=runs[key]
    print(key,"top1 correct", sum(map(top1,r.values())), "of which new candidates", sum(map(newcand,r.values())),
          "mean preds", round(sum(len(p.preds) for p in r.values())/len(r),2),
          "problems w/ any new cand", sum(len(p.preds)>10 for p in r.values()))
