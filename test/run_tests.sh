#!/bin/bash
# Quick validation suite (a few minutes on a laptop). Run from anywhere: test/run_tests.sh
set -uo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; J="julia --project=$H/code/env -t 4"
echo "== 1. package sync";              bash "$H/test/check_package_sync.sh"
echo "== 2. fast projected kernels";    $J "$H/test/test_fast_kernels.jl" 2>&1 | grep -v WARNING
echo "== 3. SR = minSR";                $J "$H/test/test_sr_minsr.jl" 2>&1 | grep -v WARNING
echo "== 4. save/load = live";          bash "$H/test/test_save_load.sh"
echo "== 5. fast = generic contraction"; bash "$H/test/test_fast_contraction.sh"
echo "== 6. lattices";                  $J "$H/code/cluster/test_lattices.jl" 2>&1 | grep -v WARNING | tail -3
echo "== 7. pair-product kernels";       $J "$H/test/test_pairproduct_kernels.jl" 2>&1 | grep -v WARNING
echo "== 8. pair-product contraction";   $J "$H/test/test_pp_contraction_4x4.jl" 2>&1 | grep -v WARNING | tail -1
echo "== 9. PP-QMC fast kernel";         $J "$H/code/qmc/test_fast_kernel_4x4.jl" 2>&1 | grep -v WARNING | tail -2
