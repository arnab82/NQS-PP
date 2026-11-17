#!/bin/bash
#
# Square Heisenberg L×L: save the Pauli-propagated W(t) (pp_propagate_save.jl, dyn_lib.sh stage "prop") so that it can
# be contracted with valence-bond projector QMC samples (submit_pp_qmc.sh, "PP-QMC"). The earlier 8×8 PP-NQS run
# (complex α = 8, λ = 4; 1e-6 + w8, t ≤ 0.4, dt = 0.05, source site 1) used pp_nqs_fused.jl, which propagates inside
# every chunk and keeps nothing; this writes the same W(t) once: same truncation, step, source site and, through
# NX/NY (not LATTICE=square), the same Hamiltonian term order as pp_nqs_fused.jl, so W(t) is identical, not just close.
#
# Measured for 8×8, 1e-6 + w8 (fused run, Quartz): |W| = 1.95 × 10⁸ strings at t = 0.4, RSS 45 GB, ≈ 2 h of propagation.
#
#   export ACCOUNT=r01859 PART=general
#   DRY_RUN_SUBMIT=1 ./submit_square_projected_dynamics.sh
#   ./submit_square_projected_dynamics.sh                      # default: RUNS="8:1e-6:8:0.4", STAGE=prop
# then, once W/DONE_xtx_* and W/DONE_ztz_* exist:
#   LATENV="LATTICE=square LX=8 LY=8" RUNDIR=/N/slate/$USER/PP-NQS/square-projected/square_8x8/c8l4/dyn_cut1e-6_w8 \
#     TAG=square_8x8_cut1e-6_w8_a8 PROBE=1 ./submit_pp_qmc.sh
# STAGE=contract (PP-NQS) needs a trained state at <run dir>/rbm_square_<L>x<L>_proj_a8_l4.* (STATE_STEM overrides).
# Output: $SQUARE_BASE_DIR/square_<L>x<L>/c8l4/dyn_cut<cut>_w<w>/{logs,results}; W(t) on /N/scratch (30-day purge).
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
BASE_DIR="${SQUARE_BASE_DIR:-/N/slate/$USER/PP-NQS/square-projected}"
RUNS="${RUNS:-8:1e-6:8:0.4}"; STAGE="${STAGE:-prop}"; export STAGE
A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"; CX="${COMPLEX:-1}"; OBSERVABLES="${OBSERVABLES:-xtx ztz}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
source "$NQS_CLUSTER_DIR/dyn_lib.sh"
cfg() {   # prop cpus  prop mem  prop time  | chunks  samples  cpus  mem  time
    case "$1" in
        6|8) echo "64 128G 12:00:00 24 500 64 128G 24:00:00" ;;
        *)   echo "64 240G 48:00:00 24 250 64 200G 24:00:00" ;;
    esac
}
for run in $RUNS; do
    IFS=: read -r L CUT W TMAX <<< "$run"
    read -r PCPU PMEM PTT NCH NS CPU MEM TT <<< "$(cfg "$L")"
    PMEM="${PROP_MEM:-$PMEM}"; MAXT=$(maxterms_for "$PMEM" $((L * L)))
    PTT="${PROP_TIME:-$PTT}"; NCH="${N_CHUNKS:-$NCH}"; NS="${N_SAMPLES:-$NS}"; CPU="${CHUNK_CPUS:-$CPU}"
    MEM="${CHUNK_MEM:-$MEM}"; TT="${TASK_TIME:-$TT}"
    D="$BASE_DIR/square_${L}x${L}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"
    STEM="${STATE_STEM:-$D/rbm_square_${L}x${L}_proj_a${A}_l${LAM}}"
    submit_dyn_run "$L" "$CUT" "$W" "$TMAX" "$D" "$STEM" "square_${L}x${L}_cut${CUT}_w${W}_a${A}" \
        "NX=$L NY=$L" "$PCPU" "$PMEM" "$PTT" "$MAXT" "$NCH" "$NS" "$CPU" "$MEM" "$TT" "$A" "$CX"
done
echo; echo "Propagation: tail -n 2 $BASE_DIR/square_*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/dyn_*/logs/prop_*.out ; finished: DONE_* next to the W(t) files (pp_status.sh 4, FILTER=square)"
