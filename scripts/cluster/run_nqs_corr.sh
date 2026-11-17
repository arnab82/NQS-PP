#!/bin/bash
#
# SLURM array job: one (time chunk, sample chunk) of the PP-NQS correlation stage (nqs_corr.jl).
# Array size = TIME_N_CHUNKS × SAMPLE_N_CHUNKS. Submitted by submit_pp_nqs_campaign.sh.
##SBATCH -J NQSCorr
##SBATCH --nodes=1
##SBATCH --ntasks=1
##SBATCH --cpus-per-task=16
##SBATCH --time=24:00:00
##SBATCH --mem=96G

set -euo pipefail

NQS_CLUSTER_DIR="${NQS_CLUSTER_DIR:-${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}}"
[ -f "$NQS_CLUSTER_DIR/nqs_corr.jl" ] || { echo "nqs_corr.jl not found in NQS_CLUSTER_DIR=$NQS_CLUSTER_DIR"; exit 1; }
JULIAENV="${JULIAENV:-$(cd "$NQS_CLUSTER_DIR/../.." && pwd)}"   # default: the PauliNQS package root (scripts/cluster/../..)
: "${PAULI_CSV:?Set PAULI_CSV to the xt_evolution_*.csv written by the PP-MPS build stage}"
: "${RBM_FILE:?Set RBM_FILE to the parameters written by train_rbm.jl}"

export NTHREAD="${NTHREAD:-${SLURM_CPUS_PER_TASK:-4}}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1   # threads go to samples

module reset 2>/dev/null || true
export PATH="$HOME/.juliaup/bin:$PATH"
if julia +1.11 --version >/dev/null 2>&1; then JULIA_RUN=(julia +1.11); else JULIA_RUN=(julia); fi

echo "HOST=$(hostname)  task=${SLURM_ARRAY_TASK_ID:-${TASK_ID:-1}}  PAULI_CSV=$PAULI_CSV  RBM_FILE=$RBM_FILE"
"${JULIA_RUN[@]}" --project="$JULIAENV" -t "$NTHREAD" "$NQS_CLUSTER_DIR/nqs_corr.jl"
