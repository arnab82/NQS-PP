#!/bin/bash
#
# PP-QMC: contract a saved Pauli-propagated W(t) (pp_propagate_save.jl, kept on scratch by dyn_lib.sh) with valence-bond
# projector QMC samples of the ground state instead of an NQS (sign-free bipartite Heisenberg models only: square,
# bilayer). One array job per channel (xtx, ztz), then a post job that pools the chunks with combine_nqs_corr.jl.
# Validated on 4×4 against the exact contraction of the same W(t) (rms 0.7–0.9σ, 8000 samples; ../qmc/).
#
#   export ACCOUNT=<account> PART=general
#   PROBE=1 ./submit_pp_qmc.sh            # one task, 500 samples, t ≤ 0.3: time per step (look at logs/qmc_*.out)
#   ./submit_pp_qmc.sh                    # full: N_CHUNKS × N_SAMPLES per channel
# Defaults: bilayer 6×6×2, J⊥ = 1, the 1e-6 + w8 run of submit_bilayer_projected_dynamics.sh. Override:
#   LATENV="LATTICE=bilayer LX=8 LY=8 JPERP=1" RUNDIR=<…/dyn_cut1e-6_w8> TAG=bilayer_8x8_Jp1_cut1e-6_w8_a8
# Optional: N_CHUNKS (4), N_SAMPLES (2000), CPUS (64), MEM (64G), TIME (12:00:00), T_MAX (0.4), QMC_M (20 N), W_DIR.
# ARRAY_XTX / ARRAY_ZTZ: task list per channel instead of 1-N_CHUNKS (e.g. resubmitting only missing chunks); "none" skips it.
# Output: $RUNDIR/qmc_results/nqs_corr_<obs>_<TAG>_vbqmc_t1_s<k>.csv and …_vbqmc_combined.csv (method vb_qmc).
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"; if [ -z "${JULIAENV:-}" ]; then if [ -d "$PKG/env" ]; then JULIAENV="$PKG/env"; else JULIAENV="$(cd "$PKG/.." && pwd)"; fi; fi   # cluster bundle env/ or the PauliNQS root
LATENV="${LATENV:-LATTICE=bilayer LX=6 LY=6 JPERP=1}"
RUNDIR="${RUNDIR:-/N/slate/$USER/PP-NQS/bilayer-projected/bilayer_6x6_Jp1/c8l4/dyn_cut1e-6_w8}"
TAG="${TAG:-bilayer_6x6_Jp1_cut1e-6_w8_a8}"
if [ -z "${W_DIR:-}" ]; then
    if [ -d "$RUNDIR/W" ]; then W_DIR="$RUNDIR/W"; else W_DIR="/N/scratch/$USER/PP-NQS/${RUNDIR#/N/slate/$USER/PP-NQS/}/W"; fi
fi
PROBE="${PROBE:-0}"
NCH="${N_CHUNKS:-4}"; NS="${N_SAMPLES:-2000}"; CPU="${CPUS:-64}"; MEM="${MEM:-64G}"; TT="${TIME:-12:00:00}"; TMAX="${T_MAX:-0.4}"
[ "$PROBE" = 1 ] && { NCH=1; NS=500; TMAX=0.3; TT=02:00:00; }
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
R="$RUNDIR/qmc_results"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$R" "$RUNDIR/logs"
for obs in xtx ztz; do
    ls "$W_DIR"/W_${obs}_${TAG}_t0.bin >/dev/null 2>&1 || { echo "no W(t) for $obs in $W_DIR (W_${obs}_${TAG}_t*.bin): skipped"; continue; }
done
jobs=()
for obs in xtx ztz; do
    lab="${obs}_${TAG}"
    [ -f "$W_DIR/W_${lab}_t0.bin" ] || [ "$DRY_RUN_SUBMIT" = 1 ] || continue
    case "$obs" in xtx) ARR="${ARRAY_XTX:-1-$NCH}" ;; ztz) ARR="${ARRAY_ZTZ:-1-$NCH}" ;; esac
    [ "$ARR" = none ] && { echo "[$obs] skipped (ARRAY none)"; continue; }
    j=$(submit sbatch --parsable -J "qc_${obs}_${TAG}" -A "$ACCOUNT" -p "$PART" --array="$ARR" -N1 -n1 -c"$CPU" --mem="$MEM" -t "$TT" \
            -o "$RUNDIR/logs/qmc_${obs}_%A_%a.out" \
            --wrap="export PATH=\$HOME/.juliaup/bin:\$PATH OMP_NUM_THREADS=1; export $LATENV W_DIR=$W_DIR W_LABEL=$lab OBSERVABLE=$obs SOURCE_SITE=1 N_SAMPLES=$NS SAMPLE_CHUNK=\$SLURM_ARRAY_TASK_ID T_MAX=$TMAX ${QMC_M:+QMC_M=$QMC_M }; $JL --project=$JULIAENV -t $CPU $NQS_CLUSTER_DIR/pp_qmc_contract.jl $R/nqs_corr_${lab}_vbqmc_t1_s\$SLURM_ARRAY_TASK_ID.csv")
    echo "[$obs] tasks $ARR × $NS samples, $CPU CPUs $MEM $TT -> $j"; jobs+=("$j")
done
if [ "${#jobs[@]}" -gt 0 ] && [ "$PROBE" != 1 ]; then
    post="export PATH=\$HOME/.juliaup/bin:\$PATH"
    for obs in xtx ztz; do post+=" && $JL --project=$JULIAENV $NQS_CLUSTER_DIR/combine_nqs_corr.jl $R ${obs}_${TAG}_vbqmc"; done
    pj=$(submit sbatch --parsable --dependency=afterany:"$(IFS=:; echo "${jobs[*]}")" -J "qo_${TAG}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c2 --mem=16G -t 01:00:00 \
            -o "$RUNDIR/logs/qmc_post_%j.out" --wrap="$post")
    echo "[post] combine -> $pj"
fi
echo "W(t): $W_DIR   results: $R   progress: tail -n 3 $RUNDIR/logs/qmc_*.out"
