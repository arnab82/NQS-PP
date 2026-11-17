#!/bin/bash
# End-to-end example on the 4×4 triangular Heisenberg model (16 sites: everything can be checked exactly).
#   1. train a C6v-projected complex RBM (α = 4, spin penalty λ = 4, cold start, no sign prior)   train_projected.jl
#   2. independent check on fresh samples: E/N vs exact, var(E)/N, ⟨S²⟩                           check_projected.jl
#   3. exact dynamics of the exact ground state and of the trained state (statevector, t ≤ 1)    test_lattice_trotter.jl,
#                                                                                               test_projected_dynamics.jl
#   4. bands at every k of the 4×4 grid, trained state vs exact (PSD-Prony rank 1 / 2)            compare_proj_exact.jl
# Default ITERS=600 (~5–10 min on a laptop, gives +0.1 % and bands within ~0.01 J); ITERS=100 only tests the pipeline
# (the state is still far from converged after 100 iterations).
#   example/run_example_4x4.sh [output dir]
set -euo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; P="${PAULINQS:-$(cd "$H/../NQS-PP" && pwd)}"; C="$P/scripts";   # PauliNQS checkout (branch main)
 O="${1:-$H/example/output}"; mkdir -p "$O"
J="julia --project=$H/env -t ${THREADS:-4}"; ITERS="${ITERS:-600}"
export LATTICE=triangular LX=4 LY=4
echo "== 1. training ($ITERS iterations)"
ALPHA=4 COMPLEX=1 S2_LAMBDA=4 N_SAMPLES=2000 ITERS="$ITERS" PG_CHARS=auto E_REF=-2.1388787294 OUT="$O/rbm_tri_4x4" \
    $J "$C/train_projected.jl" > "$O/train.log" 2>&1
grep -E "irrep|best sampled|EXACT" "$O/train.log"
echo "== 2. independent check"
ALPHA=4 COMPLEX=1 STEM="$O/rbm_tri_4x4" N_SAMPLES=20000 S2_SAMPLES=5000 E_REF=-2.1388787294 REF_NAME=exact_Lanczos \
    $J "$C/check_projected.jl" 2>&1 | grep -v WARNING | tee "$O/check.txt"
echo "== 3. exact dynamics (exact ground state, trained state)"
$J "$P/test/test_lattice_trotter.jl" 1 1.0 "$O/exact_c1.csv" > "$O/exact_dyn.log" 2>&1
ALPHA=4 STEM="$O/rbm_tri_4x4" $J "$P/test/test_projected_dynamics.jl" 1 1.0 "$O/proj_c1.csv" > "$O/proj_dyn.log" 2>&1
grep "fidelity" "$O/proj_dyn.log"
echo "== 4. bands"
$J "$H/local_4x4_checks/data/triangular/bands/compare_proj_exact.jl" "$O/exact_c1.csv" "$O/proj_c1.csv" "$O/bands.csv" 2>&1 | grep -v WARNING
python3 - "$O/bands.csv" <<'PY'
import sys, pandas as pd
d = pd.read_csv(sys.argv[1]); q = d[(d["T"] == 1.0) & (d["rank"] == 1)]
print(f"rank 1, t ≤ 1: max |ω_RBM − ω_exact| = {(q.proj_dom - q.exact_dom).abs().max():.3f} J over {len(q)} k-points; "
      f"max |ΔC|/|C(0)| = {q.maxdC.max():.3f}")
PY
