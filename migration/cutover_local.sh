#!/bin/bash
# cutover_local.sh -- one-time switch of this machine to the two-branch layout (run when no local job uses NQS-PP/code):
#   ~/arnab/workspace/NQS-PP        -> branch main  (PauliNQS.jl package)
#   ~/arnab/workspace/NQS-PP-study  -> branch study (paper and research work; git worktree of the same repository)
# 1. untracked and locally modified study files (states, operators, run outputs) move from NQS-PP to NQS-PP-study
# 2. NQS-PP switches to main; 3. PP-Dynamics scripts are repointed (code/ -> PauliNQS layout); 4. study env instantiated.
set -euo pipefail
A=~/arnab/workspace/NQS-PP; B=~/arnab/workspace/NQS-PP-study
if pgrep -f "NQS-PP/code|\.\./\.\./code/|run_conv.sh|run_mps_t03b.sh" > /dev/null; then echo "a local job still uses NQS-PP/code: wait"; exit 1; fi
cd "$A"; [ -d code ] || { echo "already cut over (no code/)"; exit 0; }   # the old pre-split main is also called main
[ -d .github ] && git ls-files -o .github | while read -r f; do mkdir -p "$B/migration/old_untracked/$(dirname "$f")"; mv "$f" "$B/migration/old_untracked/$f"; done
STUDY_DIRS="benchmarks local_4x4_checks manuscript cluster-submission paper theory failed_approaches example"
# 1. untracked and ignored files: move (same disk, instant); locally modified tracked files: copy (the switch restores them)
for d in $STUDY_DIRS code test; do
  [ -d "$d" ] || continue
  git ls-files -o "$d" | while read -r f; do [ -e "$B/$f" ] && continue; mkdir -p "$B/$(dirname "$f")"; mv "$f" "$B/$f"; done
  git ls-files -m "$d" | while read -r f; do [ -f "$f" ] && { mkdir -p "$B/$(dirname "$f")"; cp -p "$f" "$B/$f"; }; done
done
git checkout -- . && rm -rf $STUDY_DIRS code test        # what is left are tracked files, identical on branch study
# 2. switch to the package branch
git switch main && git pull --ff-only origin main
# 3. PP-Dynamics: references to NQS-PP/code -> PauliNQS layout
python3 "$B/migration/repoint_to_paulinqs.py" ~/arnab/workspace/PP-Dynamics --apply
# 4. environments
julia --project="$A" -e 'using Pkg; Pkg.instantiate(); using PauliNQS'
julia --project="$B/env" -e 'using Pkg; Pkg.instantiate(); using PauliNQS; println("study env OK")'
echo "done: NQS-PP on main, NQS-PP-study on study"
