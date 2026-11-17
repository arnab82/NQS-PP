#!/bin/bash
#
# SLURM array task: one sample chunk of pp_nqs_fused.jl (propagate X_c(t) + contract with the RBM).
# Submitted by submit_pp_nqs_fused.sh; array size = SAMPLE_N_CHUNKS.
set -euo pipefail

NQS_CLUSTER_DIR="${NQS_CLUSTER_DIR:-${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}}"
[ -f "$NQS_CLUSTER_DIR/pp_nqs_fused.jl" ] || { echo "pp_nqs_fused.jl not found in NQS_CLUSTER_DIR=$NQS_CLUSTER_DIR"; exit 1; }
JULIAENV="${JULIAENV:-$(cd "$NQS_CLUSTER_DIR/../.." && pwd)}"   # default: the PauliNQS package root (scripts/cluster/../..)
: "${RBM_FILE:?Set RBM_FILE}"
if [ -n "${REQUIRE_FILE:-}" ] && [ ! -f "$REQUIRE_FILE" ]; then      # e.g. <stem>.done: the RBM training must be finished
    echo "REQUIRE_FILE=$REQUIRE_FILE missing: the RBM is not finished training; not running"; exit 1
fi

export NTHREAD="${NTHREAD:-${SLURM_CPUS_PER_TASK:-4}}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1      # threads go to samples

module reset 2>/dev/null || true
export PATH="$HOME/.juliaup/bin:$PATH"
if julia +1.11 --version >/dev/null 2>&1; then JULIA_RUN=(julia +1.11); else JULIA_RUN=(julia); fi

echo "HOST=$(hostname) task=${SLURM_ARRAY_TASK_ID:-${TASK_ID:-1}} L=${NX:-?} RBM_FILE=$RBM_FILE OUTDIR=${OUTDIR:-}"
"${JULIA_RUN[@]}" --project="$JULIAENV" -t "$NTHREAD" "$NQS_CLUSTER_DIR/pp_nqs_fused.jl"
