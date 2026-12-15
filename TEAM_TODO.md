# Before pushing and submitting (Tue Dec 15, 11:55 PM EST)

## 1. Each RQ owner
Fill in your folder's README (`rq3_rq4/`, `rq5/`, `rq6/`) so a stranger can reproduce your tables and figures from a clean clone:
- exact commands, in order
- Python / pyright versions and machine
- your changes to the authors' code as a patch file (`cd ~/TypeCare && git diff > <your-folder>/rqN.patch`)
- your analysis scripts and small result files (CSV/JSON/txt). No pickles, no data, no virtual environments.
- the script that makes each figure in the report

## 2. Naina
- Cluster files are already in `cluster/`.
- Check `README.md` commands against what you actually ran (especially how the authors' evaluation is called in `cluster/rq1_merge.sbatch`).

## 3. Everyone
- Agree on `CONTRIBUTIONS.md` and paste it into the report as an appendix.
- Make the repo **public**, or add the TA and professor as collaborators. Staff must be able to open it.
- Test from a clean clone: read the README as if you had never seen the project.
- Canvas submission (one member): report PDF with the contributions appendix, the repo link, the slides PDF.

## Push to GitHub
```bash
cd typecare-replication
git init -b main
git add .
git commit -m "Replication package: RQ1-RQ6"
# create an empty repo on github.com (public), then:
git remote add origin https://github.com/<user>/<repo>.git
git push -u origin main
```
Teammates: `git clone`, add your folder, `git pull --rebase` before every `git push`.
