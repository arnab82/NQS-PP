#!/bin/bash
#
# Shastry–Sutherland PP-NQS dynamics with the states of submit_ss_projected_large.sh (same SS_BASE_DIR), staged as in
# dyn_lib.sh, plus an exact-state reference at J′/J = 0.63:
#   STAGE=prop       propagate W(t) once per (run, channel), saved to scratch (does not need the trained state)
#   STAGE=contract   chunks that contract the saved W(t) with the trained state (only for finished states, <stem>.done)
#   STAGE=dimer      J′/J = 0.63 only: the same propagation contracted EXACTLY with the dimer-singlet product (the exact
#                    ground state): no NQS, no sampling (cluster/dimer_pp_exact.jl; one job per channel). Comparing it with
#                    the contraction of the same size isolates the sampling error; its own truncation error is checked by
#                    running a second cutoff/weight.
#   Default STAGE="prop contract dimer".
# Runs (RUNS = L:J′:cutoff:weight:t_max), channels xtx and ztz, source site 1:
#   6:0.63:1e-6:8:0.4  6:0.72:1e-6:8:0.4  6:0.80:1e-6:8:0.4   8:<same J′>:1e-6:8:0.4   10:<same J′>:2e-6:8:0.4
# Sized for Big Red 200 (256 GB nodes, 96 h): propagation 240G; the J1–J2 runs of the same sizes needed ≤ 172 GB at
# t = 0.45 (6×6, w8), 104 GB at 0.40 (8×8, w8), 37 GB at 0.40 (10×10, 2e-6 w8); Shastry–Sutherland has fewer bonds.
# A propagation stopped by MAX_TERMS / walltime keeps every step written and the chunks contract up to there.
# The four basis sites of a cell are related by the p4g glides and rotations, so source site 1 suffices; the post
# processing rebuilds the other sources by symmetry.
#
#   export ACCOUNT=<account> PART=general
#   DRY_RUN_SUBMIT=1 ./submit_ss_projected_dynamics.sh        # preview
#   ./submit_ss_projected_dynamics.sh                          # 6×6 now (states shipped with the package); 8, 10 later
#   RUNS="8:0.63:1e-6:8:0.4 8:0.72:1e-6:8:0.4 8:0.80:1e-6:8:0.4" ./submit_ss_projected_dynamics.sh   # contraction waits
#                                                                                   # for the training checks (ssc_*)
# Optional: OBSERVABLES (xtx ztz), PROP_MEM, PROP_TIME, N_CHUNKS, N_SAMPLES, CHUNK_CPUS, CHUNK_MEM, TASK_TIME, BOND_MOVES.
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
BASE_DIR="${SS_BASE_DIR:-/N/slate/$USER/PP-NQS/ss-projected}"
RUNS="${RUNS:-6:0.63:1e-6:8:0.4 6:0.72:1e-6:8:0.4 6:0.80:1e-6:8:0.4}"
A="${ALPHA:-4}"; LAM="${LAMBDA:-4}"; BM="${BOND_MOVES:-0.5}"; OBSERVABLES="${OBSERVABLES:-xtx ztz}"
STAGE="${STAGE:-prop contract dimer}"; export STAGE
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
source "$NQS_CLUSTER_DIR/dyn_lib.sh"
# per size: prop cpus  prop mem  prop time  max terms | chunks  samples  cpus  mem  time
cfg() {
    case "$1" in
        6)  echo "64 240G 96:00:00 0 24 1000 64 64G 24:00:00" ;;
        8)  echo "64 240G 96:00:00 0 16 500  64 64G 24:00:00" ;;
        *)  echo "64 240G 96:00:00 0 16 400  64 96G 36:00:00" ;;
    esac
}
for run in $RUNS; do
    IFS=: read -r L JP CUT W TMAX <<< "$run"
    C=$((L / 2))
    read -r PCPU PMEM PTT MAXT NCH NS CPU MEM TT <<< "$(cfg "$L")"
    PMEM="${PROP_MEM:-$PMEM}"; MAXT=$(maxterms_for "$PMEM" $((L * L)))
    PTT="${PROP_TIME:-$PTT}"; NCH="${N_CHUNKS:-$NCH}"; NS="${N_SAMPLES:-$NS}"; CPU="${CHUNK_CPUS:-$CPU}"
    MEM="${CHUNK_MEM:-$MEM}"; TT="${TASK_TIME:-$TT}"
    PR=neel; [ "$JP" = 0.63 ] && PR=dimer
    D="$BASE_DIR/ss_${L}x${L}_jp${JP}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; STEM="$D/rbm_ss_${L}x${L}_jp${JP}_proj_a${A}_l${LAM}"
    LATENV="LATTICE=shastry_sutherland LX=$C LY=$C J1=1 J2=$JP PRIOR=$PR BOND_MOVES=$BM"
    if has_stage prop || has_stage contract; then
        submit_dyn_run "$L" "$CUT" "$W" "$TMAX" "$D" "$STEM" "ss_${L}x${L}_jp${JP}_cut${CUT}_w${W}_a${A}" \
            "$LATENV" "$PCPU" "$PMEM" "$PTT" "$MAXT" "$NCH" "$NS" "$CPU" "$MEM" "$TT" "$A" 1 "ssc_${L}_${JP}"
    fi
    if has_stage dimer && [ "$JP" = 0.63 ]; then
        R="$D/dyn_cut${CUT}_w${W}/results"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$R" "$D/dyn_cut${CUT}_w${W}/logs"
        for ch in x z; do
            out="$R/dimer_exact_ss_${L}x${L}_jp${JP}_cut${CUT}_w${W}_${ch}.csv"
            if [ -f "$out" ] && [ "$(tail -n 1 "$out" | cut -d, -f1)" = "$(printf '%.6f' "$TMAX")" ]; then echo "[dimer $ch] done: $out"; continue; fi
            dj=$(submit sbatch --parsable -J "sdx_${L}_${ch}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$PCPU" --mem="$PMEM" -t "$PTT" \
                    -o "$D/dyn_cut${CUT}_w${W}/logs/dimer_${ch}_%j.out" \
                    --wrap="export PATH=\$HOME/.juliaup/bin:\$PATH OMP_NUM_THREADS=1; export $LATENV PAULI_CUTOFF=$CUT WEIGHT_TRUNCATION=$W DT=0.05 CHANNELS=$ch; $JL --project=$JULIAENV -t $PCPU $NQS_CLUSTER_DIR/dimer_pp_exact.jl 1 $TMAX $out")
            echo "[dimer $ch] exact dimer-product contraction, $PCPU CPUs $PMEM $PTT -> $dj"
        done
    fi
done
echo; echo "Propagation: tail -n 2 $BASE_DIR/*/c${A}l${LAM}/dyn_*/logs/prop_*.out ; exact dimer: tail -n 2 $BASE_DIR/*/c${A}l${LAM}/dyn_*/logs/dimer_*.out"
