#!/bin/bash
#
# 4x4 smoke test for the PP-NQS pipeline (a few minutes on a laptop or one cluster core set).
#
#   cd file-transfer-NQS/smoke_test && JULIAENV=$PWD/../env ./run_smoke_test.sh
#
# 1. trains a 4x4 RBM for 100 minSR iterations (checks train_rbm.jl; energy should approach
#    E/N ≈ −2.807 in Pauli units)
# 2. runs the correlation stage as 2 array tasks (2 time chunks) on a 4x4 X_2(t) trajectory in the
#    PP-MPS CSV format, using the shipped trained RBM
# 3. combines the tasks and compares C_j(t), all 16 sites j, t = 0 … 0.15, with exact values.
# 4. fused route (the one submit_pp_nqs_fused.sh uses): propagate + contract in one job (2 sample
#    chunks), combine, D4-symmetrise, compare with exact DMRG. Needs JULIAENV = ../env (PauliOperators).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CL="$HERE/../cluster"
: "${JULIAENV:?Set JULIAENV to ../env after running ../env/setup_env.sh}"
export PATH="$HOME/.juliaup/bin:$PATH"
if julia +1.11 --version >/dev/null 2>&1; then JULIA=(julia +1.11); else JULIA=(julia); fi
THREADS="${THREADS:-4}"
OUT="$HERE/smoke_out"; rm -rf "$OUT"; mkdir -p "$OUT"

echo "== 1. train_rbm.jl (4x4, 100 iterations)"
NX=4 NY=4 ALPHA=2 ITERS=100 N_SAMPLES=1000 NCHAINS=16 OUTDIR="$OUT" CHECKPOINT_EVERY=50 RESUME=0 \
    "${JULIA[@]}" --project="$JULIAENV" -t "$THREADS" "$CL/train_rbm.jl" | grep -E "STARTED|^ +(1|50|100) |wrote"

echo "== 2. nqs_corr.jl as 2 array tasks"
for k in 1 2; do
    NX=4 NY=4 SOURCE_SITE=2 PAULI_CSV="$HERE/xt_evolution_4x4_N16_smoke.csv" \
    RBM_FILE="$HERE/rbm_4x4_alpha2.bin" ALPHA=2 N_SAMPLES=20000 NCHAINS=32 \
    TIME_N_CHUNKS=2 SAMPLE_N_CHUNKS=1 TASK_ID=$k OUTDIR="$OUT/results" RUN_LABEL=smoke \
        "${JULIA[@]}" --project="$JULIAENV" -t "$THREADS" "$CL/nqs_corr.jl" | grep -E "task|^t="
done

echo "== 3. combine + compare with exact"
"${JULIA[@]}" --project="$JULIAENV" "$CL/combine_nqs_corr.jl" "$OUT/results" smoke
"${JULIA[@]}" --project="$JULIAENV" "$HERE/check_smoke.jl" "$OUT/results/nqs_corr_smoke_combined.csv" "$HERE/reference_4x4.csv"

echo "== 4. fused route: pp_nqs_fused.jl (2 chunks) + combine + D4 symmetrisation"
for k in 1 2; do
    NX=4 SOURCE_SITE=2 PAULI_CUTOFF=1e-4 WEIGHT_TRUNCATION=0 T_MAX=0.15 RBM_FILE="$HERE/rbm_4x4_alpha2.bin" ALPHA=2 \
    N_SAMPLES=10000 SAMPLE_N_CHUNKS=2 TASK_ID=$k OUTDIR="$OUT/fused" RUN_LABEL=fused \
        "${JULIA[@]}" --project="$JULIAENV" -t "$THREADS" "$CL/pp_nqs_fused.jl" | grep -E "STARTED|^ +0\."
done
"${JULIA[@]}" --project="$JULIAENV" "$CL/combine_nqs_corr.jl" "$OUT/fused" fused
python3 "$CL/symmetrize_corr.py" "$OUT/fused/nqs_corr_fused_combined.csv" "$OUT/fused/sym.csv" --L 4
"${JULIA[@]}" --project="$JULIAENV" "$HERE/check_smoke.jl" "$OUT/fused/sym.csv" "$HERE/reference_4x4.csv" --dmrg-only
