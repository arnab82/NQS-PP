#!/bin/bash
#
# SLURM job: train the RBM ground state (train_rbm.jl). Submitted by submit_pp_nqs_campaign.sh;
# can also be run by hand:  NX=10 NY=10 ALPHA=2 OUTDIR=... sbatch [flags] run_train_rbm.sh
##SBATCH -J NQSTrain
##SBATCH --nodes=1
##SBATCH --ntasks=1
##SBATCH --cpus-per-task=16
##SBATCH --time=48:00:00
##SBATCH --mem=64G

set -euo pipefail

NQS_CLUSTER_DIR="${NQS_CLUSTER_DIR:-${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}}"
[ -f "$NQS_CLUSTER_DIR/train_rbm.jl" ] || { echo "train_rbm.jl not found in NQS_CLUSTER_DIR=$NQS_CLUSTER_DIR"; exit 1; }
JULIAENV="${JULIAENV:-$(cd "$NQS_CLUSTER_DIR/../.." && pwd)}"   # default: the PauliNQS package root (scripts/cluster/../..)

export NTHREAD="${NTHREAD:-${SLURM_CPUS_PER_TASK:-4}}"
# minSR spends its time in one Ns×Ns solve per iteration: let BLAS use the cores.
export OPENBLAS_NUM_THREADS="${BLAS_THREADS:-$NTHREAD}"
export MKL_NUM_THREADS="$OPENBLAS_NUM_THREADS"
export OMP_NUM_THREADS=1

module reset 2>/dev/null || true
export PATH="$HOME/.juliaup/bin:$PATH"
if julia +1.11 --version >/dev/null 2>&1; then JULIA_RUN=(julia +1.11); else JULIA_RUN=(julia); fi

echo "HOST=$(hostname)  NX=${NX:-10} NY=${NY:-10} ALPHA=${ALPHA:-2} ITERS=${ITERS:-2000} OUTDIR=${OUTDIR:-}"
"${JULIA_RUN[@]}" --project="$JULIAENV" -t "$NTHREAD" "$NQS_CLUSTER_DIR/train_rbm.jl"
