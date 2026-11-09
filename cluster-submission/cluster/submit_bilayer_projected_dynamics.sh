#!/bin/bash
#
# Square bilayer (J⊥ = 1): PP-NQS dynamics C_j(t) = ⟨ψ_P|σ^a_c(t) σ^a_j|ψ_P⟩ (a = x, z) with the C4v-projected complex
# α = 8, λ = 4 singlet states of submit_bilayer_projected_large.sh (same BASE_DIR), in three stages (dyn_lib.sh):
#   STAGE=prop       propagate W(t) once per (run, channel) and save it to Slate (does not need the trained state)
#   STAGE=contract   sample chunks that only contract the saved W(t); only for finished states (<stem>.done)
#   post (with contract) combine the chunks, then delete the saved W(t) unless KEEP_W=1
# Default STAGE="prop contract".
#
# Runs (RUNS = L:cutoff:weight:t_max): 6:1e-6:8:0.4  8:1e-6:8:0.4  10:1e-6:8:0.35  12:5e-6:8:0.4
# 500 samples per chunk; 24 / 20 / 16 / 12 chunks. Estimates from the earlier bilayer w8 runs (measured propagation
# time and memory); the projected complex α = 8 contraction taken as ~10× the old plain α = 4 cost per sample (rough):
#   run              propagation memory / time   W(t) files per channel   contraction per chunk (500 samples)
#   6×6   1e-6 w8    ~300 GB / ~15–20 h          ~80 GB                   ~5 h
#   8×8   1e-6 w8    ~400–450 GB / ~38 h         ~110 GB                  ~10 h
#   10×10 1e-6 w8    ~350 GB at 0.35 / ~52 h     ~100 GB                  ~10 h
#   12×12 5e-6 w8    138 GB / ~22 h              ~45 GB                   ~6 h
# Propagation: 500 GB nodes (Quartz) for 6, 8, 10; 12×12 fits a 240 GB node. Chunks: 240 GB nodes (200G).
# Compared with propagating in every chunk this cuts the total from ~5,700 to ~1,600 node-hours.
#
#   export ACCOUNT=<account> PART=general
#   Quartz:                               STAGE=prop ./submit_bilayer_projected_dynamics.sh
#   after training + propagation (either machine):   STAGE=contract ./submit_bilayer_projected_dynamics.sh
#   ARRAY=21-40 KEEP_W=1 STAGE=contract RUNS="8:1e-6:8:0.4" ...    more chunks later (needs the W(t) files kept)
# Output: $BASE_DIR/bilayer_<L>x<L>_Jp1/c8l4/dyn_cut<cut>_w<w>/{W,results,logs}/. Bands locally: NQS/lattice_bands.jl.
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
[ -n "${BASE_DIR:-}" ] && [ -z "${BILAYER_BASE_DIR:-}" ] && echo "note: ignoring BASE_DIR=$BASE_DIR (set BILAYER_BASE_DIR to change this script's folder)" >&2
BASE_DIR="${BILAYER_BASE_DIR:-/N/slate/$USER/PP-NQS/bilayer-projected}"   # own variable: a BASE_DIR exported for another system is ignored
RUNS="${RUNS:-6:1e-6:8:0.4 8:1e-6:8:0.4 10:1e-6:8:0.35 12:5e-6:8:0.4}"
JP="${JPERP:-1}"; A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"; CX="${COMPLEX:-1}"; OBSERVABLES="${OBSERVABLES:-xtx ztz}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
source "$NQS_CLUSTER_DIR/dyn_lib.sh"
# per size: prop cpus  prop mem  prop time  max terms | chunks  samples  cpus  mem  time
cfg() {
    case "$1" in
        6)  echo "64 480G 96:00:00 1500000000 24 500 64 200G 24:00:00" ;;
        8)  echo "64 480G 96:00:00 1500000000 20 500 64 200G 24:00:00" ;;
        10) echo "64 480G 96:00:00 1100000000 16 500 64 200G 24:00:00" ;;
        *)  echo "64 220G 72:00:00 155000000  12 500 64 200G 24:00:00" ;;
    esac
}
for run in $RUNS; do
    IFS=: read -r L CUT W TMAX <<< "$run"
    read -r PCPU PMEM PTT MAXT NCH NS CPU MEM TT <<< "$(cfg "$L")"
    [ -n "${PROP_MEM:-}" ] && { PMEM="$PROP_MEM"; MAXT=$(maxterms_for "$PROP_MEM" $((2 * L * L))); }
    PTT="${PROP_TIME:-$PTT}"; NCH="${N_CHUNKS:-$NCH}"; NS="${N_SAMPLES:-$NS}"; CPU="${CHUNK_CPUS:-$CPU}"
    MEM="${CHUNK_MEM:-$MEM}"; TT="${TASK_TIME:-$TT}"
    D="$BASE_DIR/bilayer_${L}x${L}_Jp${JP}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; STEM="$D/rbm_bilayer_${L}x${L}_Jp${JP}_proj_a${A}_l${LAM}"
    submit_dyn_run "$L" "$CUT" "$W" "$TMAX" "$D" "$STEM" "bilayer_${L}x${L}_Jp${JP}_cut${CUT}_w${W}_a${A}" \
        "LATTICE=bilayer LX=$L LY=$L JPERP=$JP" "$PCPU" "$PMEM" "$PTT" "$MAXT" "$NCH" "$NS" "$CPU" "$MEM" "$TT" "$A" "$CX" "bc_${L}"
done
echo; echo "Propagation: tail -n 2 $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/dyn_*/W/propagate_*.csv ; finished: ls $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/dyn_*/W/DONE_*"
