#!/bin/bash
# resubmit_missing.sh -- cancel contraction arrays and resubmit only the tasks whose output does not reach T_END.
#
# A task k of channel <obs> is complete when results/nqs_corr_<obs>_<L>x<L>_J2<J2>_cut<cut>_w<w>_a8_t1_s<k>.csv has a row at
# t >= T_END (default 0.3). Everything else (missing file, file stopped early) is resubmitted, per channel, with ARRAY=<list>
# through submit_j1j2_projected_dynamics.sh (STAGE=contract), which also submits the post (combine) job.
#
# Dry run by default (prints what it would do). APPLY=1 cancels and submits.
#   CANCEL="9064552 9064553 9064554" J2=0.5 RUN_TAG=pp_sp1112gf ./resubmit_missing.sh
#   APPLY=1 CANCEL="..." J2=0.5 RUN_TAG=pp_sp1112gf ./resubmit_missing.sh
# Other settings are passed through to the submit script unchanged; give the same ones as the original submission
# (e.g. DISCARD_BAD_CHAINS=1 N_SAMPLES=500 RUNS="8:1e-6:10:0.3"). Defaults below are the 16 Nov 2026 8x8 runs.
# OFFSET=100: submit the missing tasks as k+100 (own seeds, own files) -- a second copy on another cluster that writes to
# the same results folder without colliding with tasks 1..NTASK; whichever finishes first is used, the rest are extra samples.
set -u
cd "$(dirname "$0")"
L="${L:-8}"; CUT="${CUT:-1e-6}"; W="${W:-10}"; T_END="${T_END:-0.3}"; NTASK="${NTASK:-24}"
J2="${J2:?set J2}"; RUN_TAG="${RUN_TAG:?set RUN_TAG}"; CANCEL="${CANCEL:-}"; OFFSET="${OFFSET:-0}"
BASE_DIR="${BASE_DIR:-/N/slate/$USER/PP-NQS/j1j2-projected}"
R="$BASE_DIR/${L}x${L}_J2${J2}/c8l4_${RUN_TAG}/dyn_cut${CUT}_w${W}/results"
export DISCARD_BAD_CHAINS="${DISCARD_BAD_CHAINS:-1}" N_SAMPLES="${N_SAMPLES:-500}" RUNS="${RUNS:-${L}:${CUT}:${W}:${T_END}}"
echo "results: $R"
declare -A MISS
for obs in xtx ztz; do
    m=()
    for k in $(seq 1 "$NTASK"); do
        f="$R/nqs_corr_${obs}_${L}x${L}_J2${J2}_cut${CUT}_w${W}_a8_t1_s${k}.csv"
        if [ -f "$f" ]; then
            tmax=$(awk -F, 'NR > 1 && $1 ~ /^[0-9.]+$/ { if ($1 + 0 > m) m = $1 + 0 } END { printf "%.4f", m + 0 }' "$f")
            awk -v a="$tmax" -v b="$T_END" 'BEGIN { exit !(a + 1e-6 >= b) }' && continue
            echo "  $obs task $k: stops at t = $tmax"
        else
            echo "  $obs task $k: no file"
        fi
        m+=("$((k + OFFSET))")
    done
    MISS[$obs]=$(IFS=,; echo "${m[*]}")
    echo "$obs: $(( NTASK - ${#m[@]} ))/$NTASK complete; to submit (task ids, offset $OFFSET): ${MISS[$obs]:-none}"
done
run() { echo "+ $*"; [ "${APPLY:-0}" = 1 ] && eval "$@"; }
[ -n "$CANCEL" ] && run scancel $CANCEL
[ "${APPLY:-0}" = 1 ] && [ -n "$CANCEL" ] && sleep 5
for obs in xtx ztz; do
    [ -z "${MISS[$obs]}" ] && { echo "$obs: nothing to rerun"; continue; }
    run "FORCE_SUBMIT=1 STAGE=contract J2S=$J2 RUN_TAG=$RUN_TAG OBSERVABLES=$obs ARRAY=${MISS[$obs]} ./submit_j1j2_projected_dynamics.sh"
done
[ "${APPLY:-0}" = 1 ] || echo "(dry run: APPLY=1 to cancel and submit)"
