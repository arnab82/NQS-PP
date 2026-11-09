#!/bin/bash
#
# Triangular Heisenberg: PP-NQS dynamics with the C6v-projected complex α = 8, λ = 4 states of
# submit_triangular_projected_large.sh (same BASE_DIR), staged as in dyn_lib.sh:
#   STAGE=prop       propagate W(t) once per (run, channel), saved to Slate (does not need the trained state)
#   STAGE=contract   chunks that only contract the saved W(t); only for finished states (<stem>.done)
# Runs (RUNS = L:cutoff:weight:t_max): 6:1e-6:8:0.4  12:1e-6:6:0.4  12:2e-6:8:0.4. Channels xtx, ztz. Intended for Quartz.
# Rough estimates (triangular has 3N bonds: between the bilayer and J1–J2 growth):
#   run              propagation memory / time        contraction per chunk     chunks × samples
#   6×6   1e-6 w8    ~150–200 GB / ~20 h              ~5 h                      24 × 1000
#   12×12 1e-6 w6    ~50 GB / ~15 h                   ~4 h                      24 × 250
#   12×12 2e-6 w8    > 480 GB at 0.4 (stops ~0.35)    ~6 h                      24 × 250
# A propagation stopped by MAX_TERMS or the walltime keeps every step written; the chunks contract up to there.
#
#   export ACCOUNT=<account> PART=general
#   STAGE=prop ./submit_triangular_projected_dynamics.sh
#   STAGE=contract ./submit_triangular_projected_dynamics.sh        # after training and propagation
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
case "${BASE_DIR:-}" in *triangular*) : "${TRIANGULAR_BASE_DIR:=$BASE_DIR}" ;; esac
BASE_DIR="${TRIANGULAR_BASE_DIR:-/N/slate/$USER/PP-NQS/triangular-projected}"   # own variable: a BASE_DIR exported for another system is ignored
RUNS="${RUNS:-6:1e-6:8:0.4 12:2e-6:8:0.4}"
PRIOR="${PRIOR:-120}"; RUN_TAG="${RUN_TAG-$([ "$PRIOR" = none ] || echo "p$PRIOR")}"; export RUN_TAG   # state folder c<α>l<λ>_p120   # w8 only (2026-11-09)
A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"; OBSERVABLES="${OBSERVABLES:-xtx ztz}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
source "$NQS_CLUSTER_DIR/dyn_lib.sh"
# per run: prop cpus  prop mem  prop time  max terms | chunks  samples  cpus  mem  time
cfg() {
    case "$1" in
        6:*:8)  echo "64 480G 96:00:00 1500000000 24 1000 64 200G 24:00:00" ;;
        12:*:6) echo "64 128G 48:00:00 320000000  24 250  64 128G 24:00:00" ;;
        *:*:8)  echo "64 480G 96:00:00 1000000000 24 250  64 200G 24:00:00" ;;
        *)      echo "64 128G 48:00:00 320000000  24 500  64 128G 24:00:00" ;;
    esac
}
for run in $RUNS; do
    IFS=: read -r L CUT W TMAX <<< "$run"
    read -r PCPU PMEM PTT MAXT NCH NS CPU MEM TT <<< "$(cfg "$L:$CUT:$W")"
    [ -n "${PROP_MEM:-}" ] && { PMEM="$PROP_MEM"; MAXT=$(maxterms_for "$PROP_MEM" $((L * L))); }
    PTT="${PROP_TIME:-$PTT}"; NCH="${N_CHUNKS:-$NCH}"; NS="${N_SAMPLES:-$NS}"; CPU="${CHUNK_CPUS:-$CPU}"
    MEM="${CHUNK_MEM:-$MEM}"; TT="${TASK_TIME:-$TT}"
    D="$BASE_DIR/triangular_${L}x${L}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; STEM="$D/rbm_triangular_${L}x${L}_proj_a${A}_l${LAM}"
    submit_dyn_run "$L" "$CUT" "$W" "$TMAX" "$D" "$STEM" "triangular_${L}x${L}_cut${CUT}_w${W}_a${A}" \
        "LATTICE=triangular LX=$L LY=$L" "$PCPU" "$PMEM" "$PTT" "$MAXT" "$NCH" "$NS" "$CPU" "$MEM" "$TT" "$A" 1 "tc_${L}"
done
echo; echo "Propagation: tail -n 2 $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/dyn_*/W/propagate_*.csv ; finished: ls $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/dyn_*/W/DONE_*"
