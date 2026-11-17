#!/bin/bash
#
# J1–J2 square lattice: PP-NQS dynamics C_j(t) = ⟨ψ_P|σ^a_c(t) σ^a_j|ψ_P⟩ (a = x, z) with the C4v-projected complex α = 8,
# λ = 4 states of submit_j1j2_projected_large.sh (same BASE_DIR), in three stages (dyn_lib.sh):
#   STAGE=prop       propagate W(t) once per (run, J2, channel) and save it to Slate (does not need the trained state)
#   STAGE=contract   sample chunks that only contract the saved W(t); only for finished states (<stem>.done)
#   post (with contract) combine the chunks, then delete the saved W(t) unless KEEP_W=1
# Default STAGE="prop contract". Propagation needs the big-memory nodes for w8; the chunks fit 240 GB nodes.
#
# Runs (RUNS = space-separated L:cutoff:weight:t_max), all to t = 0.4:
#   6:1e-6:8:0.4  8:1e-6:8:0.4  10:1e-6:6:0.4  12:1e-6:6:0.4  10:2e-6:8:0.4  12:2e-6:8:0.4
# for J2 in J2S (default 0.5 0.2), channels xtx and ztz, fresh samples at every t, fast projected contraction.
#
# Estimates (6×6 J1–J2 measured to t = 0.2, extrapolated; rough). W(t) files: all saved steps of one channel.
#   run              propagation memory / time       W(t) files   contraction per chunk       chunks × samples
#   6×6   1e-6 w8    ~200 GB / ~20 h                 ~70 GB       ~5 h (2000 samples)         24 × 2000
#   8×8   1e-6 w8    ~350 GB / ~40 h                 ~120 GB      ~6 h                        24 × 500
#   10×10 1e-6 w6    ~40 GB / ~10 h                  ~20 GB       ~3 h                        24 × 500
#   12×12 1e-6 w6    ~50 GB / ~15 h                  ~30 GB       ~3 h                        24 × 250
#   10×10 2e-6 w8    ~400 GB / ~60–90 h              ~200 GB      ~3 h                        24 × 250
#   12×12 2e-6 w8    > 480 GB at 0.4 (stops ~0.35)   ~250 GB      ~5 h                        24 × 250
# A propagation that outgrows MAX_TERMS (memory) or the walltime keeps every step already written; the chunks then
# contract up to the last saved time.
#
#   export ACCOUNT=<account> PART=general
#   Quartz (500 GB):       STAGE=prop ./submit_j1j2_projected_dynamics.sh
#   after training + propagation, Big Red 200 or Quartz:   STAGE=contract ./submit_j1j2_projected_dynamics.sh
#   ARRAY=25-48 STAGE=contract RUNS="6:1e-6:8:0.4" ...   more chunks later (W(t) kept on scratch; SAMPLE_N_CHUNKS follows ARRAY)
# Output: $BASE_DIR/<L>x<L>_J2<J2>/c8l4/dyn_cut<cut>_w<w>/{W,results,logs}/; results/*_combined.csv after post.
# 2026-11-10, RBM × pair-product states (train with PP=1, folder c8l4_pp) to t = 0.6, w8 and w10. W(t) labels do not contain
# t_max and propagation is not resumed, so use REUSE_W=0 (fresh W(t) in the pp folder, not the untagged run's t ≤ 0.4 files).
# Stage prop now (state-independent); the contraction refuses pair-product states until it supports det F (ALLOW_PP=1 overrides).
#   REUSE_W=0 RUN_TAG=pp J2S=0.5 RUNS="6:1e-6:8:0.6 6:1e-6:10:0.6 8:1e-6:8:0.6 8:1e-6:10:0.6" PROP_MEM=480G STAGE=prop ./submit_j1j2_projected_dynamics.sh
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
[ -n "${BASE_DIR:-}" ] && [ -z "${J1J2_BASE_DIR:-}" ] && echo "note: ignoring BASE_DIR=$BASE_DIR (set J1J2_BASE_DIR to change this script's folder)" >&2
BASE_DIR="${J1J2_BASE_DIR:-/N/slate/$USER/PP-NQS/j1j2-projected}"   # own variable: a BASE_DIR exported for another system is ignored
RUNS="${RUNS:-6:1e-6:8:0.4 8:1e-6:8:0.4 10:2e-6:8:0.4 12:2e-6:8:0.4}"   # w8 only (2026-11-09: w6 dropped, see 6×6/8×8 cutoff study)
J2S="${J2S:-0.5 0.2}"; A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"; OBSERVABLES="${OBSERVABLES:-xtx ztz}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
source "$NQS_CLUSTER_DIR/dyn_lib.sh"
# per run: prop cpus  prop mem  prop time  max terms | chunks  samples  cpus  mem  time
cfg() {
    case "$1" in
        6:*:8)  echo "64 220G 72:00:00 620000000  24 2000 64 200G 24:00:00" ;;
        8:*:8)  echo "64 480G 96:00:00 1800000000 24 500  64 200G 24:00:00" ;;
        6:*:10) echo "64 480G 96:00:00 1800000000 24 2000 64 200G 24:00:00" ;;      # w10: as far as 480 GB allows
        8:*:10) echo "64 480G 96:00:00 1800000000 24 500  64 200G 24:00:00" ;;
        10:*:6) echo "64 128G 48:00:00 320000000  24 500  64 128G 24:00:00" ;;
        12:*:6) echo "64 128G 48:00:00 320000000  24 250  64 128G 24:00:00" ;;
        *:*:8)  echo "64 480G 96:00:00 1800000000 24 250  64 200G 24:00:00" ;;
        *)      echo "64 128G 48:00:00 320000000  24 500  64 128G 24:00:00" ;;
    esac
}
for run in $RUNS; do
    IFS=: read -r L CUT W TMAX <<< "$run"
    read -r PCPU PMEM PTT MAXT NCH NS CPU MEM TT <<< "$(cfg "$L:$CUT:$W")"
    [ -n "${PROP_MEM:-}" ] && { PMEM="$PROP_MEM"; MAXT=$(maxterms_for "$PROP_MEM" $((L * L))); }
    MAXT="${MAX_TERMS:-$MAXT}"     # explicit cap; measured 8×8 w10: 2.08e9 strings in 380 GB (≈ 185 B/string)
    PTT="${PROP_TIME:-$PTT}"; NCH="${N_CHUNKS:-$NCH}"; NS="${N_SAMPLES:-$NS}"; CPU="${CHUNK_CPUS:-$CPU}"
    MEM="${CHUNK_MEM:-$MEM}"; TT="${TASK_TIME:-$TT}"
    for J2 in $J2S; do
        D="$BASE_DIR/${L}x${L}_J2${J2}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; STEM="$D/rbm_j1j2_${L}x${L}_J2_${J2}_proj_a${A}_l${LAM}"
        submit_dyn_run "$L" "$CUT" "$W" "$TMAX" "$D" "$STEM" "${L}x${L}_J2${J2}_cut${CUT}_w${W}_a${A}" \
            "LATTICE=j1j2 LX=$L LY=$L J2=$J2" "$PCPU" "$PMEM" "$PTT" "$MAXT" "$NCH" "$NS" "$CPU" "$MEM" "$TT" "$A" 1 "jc_${L}_${J2}${RUN_TAG:+_$RUN_TAG}"
    done
done
echo; echo "Propagation: tail -n 2 $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/dyn_*/W/propagate_*.csv ; finished: ls $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/dyn_*/W/DONE_*"
