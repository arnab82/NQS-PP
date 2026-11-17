#!/bin/bash
# Quick validation suite (≈ 8 min on a laptop, also run by .github/workflows/tests.yml). Run from anywhere: test/run_tests.sh
# Every step prints PASS or FAIL; the script exits 1 if any step prints FAIL or exits with an error.
set -uo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; J="julia --project=$H/code/env -t ${NTHREADS:-4}"
LOG="$(mktemp)"; bad=0
step() {   # step <title> <command...>: run, show the output (minus WARNING lines), fail on a nonzero exit or a FAIL line
    local title="$1"; shift; echo "== $title"
    if ! "$@" > "$LOG" 2>&1; then grep -v WARNING "$LOG" | tail -20; echo "-> FAIL (exit status)"; bad=$((bad + 1)); return; fi
    grep -v WARNING "$LOG" | grep -E "PASS|FAIL|max|RESULT|Test Summary|err" | tail -6
    grep -q "FAIL" "$LOG" && bad=$((bad + 1))
    grep -qi "pass" "$LOG" || { echo "-> FAIL (no PASS line)"; bad=$((bad + 1)); }
}
step "1. package sync"               bash "$H/test/check_package_sync.sh"
step "2. fast projected kernels"     $J "$H/test/test_fast_kernels.jl"
step "3. SR = minSR"                 $J "$H/test/test_sr_minsr.jl"
step "4. save/load = live"           bash "$H/test/test_save_load.sh"
step "5. fast = generic contraction" bash "$H/test/test_fast_contraction.sh"
step "6. lattices"                   $J "$H/code/cluster/test_lattices.jl"
step "7. pair-product kernels"       $J "$H/test/test_pairproduct_kernels.jl"
step "8. pair-product contraction"   $J "$H/test/test_pp_contraction_4x4.jl"
step "9. PP-QMC fast kernel"         $J "$H/code/qmc/test_fast_kernel_4x4.jl"
rm -f "$LOG"
[ $bad = 0 ] && { echo "ALL TESTS PASSED"; exit 0; } || { echo "$bad STEP(S) FAILED"; exit 1; }
