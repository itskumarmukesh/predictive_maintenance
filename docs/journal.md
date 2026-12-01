## Phase 0: setup (2026-10-27)
**Did:** Created a clean conda environment (`predictive`), pinned four libraries in
requirements.txt, built the folder structure, started Git on `main`, pushed to
GitHub, and wrote the problem statement, success criteria and data provenance.

**Mistake:** I committed the 14 raw data files. My .gitignore listed `data/raw/`
but the files were in `data/CMAPSSData/`, so the rule never matched. My first
requirements.txt also had 379 lines because `pip freeze` ran in base Anaconda.

**How I caught it:** `git ls-files` lists everything Git tracks, and the data was in it.

**Fix:** `git rm -r --cached` (untrack, keep on disk), moved files to `data/raw/`,
`git check-ignore -v` to prove the rule matches, `git commit --amend` to rewrite
my only commit, `git push --force-with-lease`. New env + 4-line requirements.txt.

**Lessons:** .gitignore does not affect files Git already tracks. Read `git status`
before `git add .`. Force-push only on a branch nobody else uses.

## Phase 1, part 1: first look at FD001 train (2026-10-27)
**Did:** Loaded train_FD001 with `sep=r"\s+"` and `header=None`, named the 26
columns, checked dtypes, missing values, duplicates and engine lifetimes.

**Saw:** 20,631 rows, 26 columns, nothing missing, no duplicates, 100 engines.
Lifetimes run 128-362 cycles (mean 206, median 199). Seven columns are constant
(op3, s1, s5, s10, s16, s18, s19), s6 is nearly constant, s17 is integer-valued.

**Surprised me:** The readme implies 26 sensors but the data has 21. The std of
s5 and s16 is about 1e-15, not 0: floating-point noise.

**Open questions:** Are the extreme s9/s14 values at the end of engine life?
Are the constants still constant in FD002/FD004 (six operating conditions)?

**Interview answers (my words):**
1. Models never complain about bad data, they just give bad answers. With
   `sep=" "`, trailing spaces can create empty extra columns, so the column
   count is wrong.
2. Raw data bloats the repo and may carry license limits. A teammate follows
   the source URL and date in data/README.md (later, a download script).
3. I counted: 26 columns - 5 (unit, cycle, 3 settings) = 21 sensors. Check
   documentation against the data itself.
 
**Found:** My engine-count assertion failed on FD004. I collected all counts in
one table. The files have 249 train / 248 test engines, and RUL_FD004.txt has 248
values, so NASA's readme has the two numbers swapped. Test lifetimes (last cycle
+ RUL) match train lifetimes (mean about 206, median 199), so the test set is
drawn from the same fleet. True RUL at cut-off ranges 7-145.

**Lesson:** A failed assertion is a finding. Gather all the evidence in one
table, find an independent source (the RUL file length), and document the
discrepancy instead of editing raw files or loosening the check.