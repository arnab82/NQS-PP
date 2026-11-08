#!/bin/bash
#
# Move the PENDING tasks of the 8×8 complex α = 8 singlet campaign (submit_heis8_singlet_campaign.sh COMPLEX=1) from
# Quartz to Big Red 200. Running tasks stay where they are. A chunk's seed depends only on its task number and the
# results are on Slate (shared), so the same task numbers resubmitted on Big Red write the same chunk files.
# The no-cap arrays (w0, 360G per task) need more than a Big Red node and are left on Quartz.
#
#   Quartz:       ./heis8_move_pending.sh record     # lists the pending tasks and the settings of a running task
#                 CONFIRM=1 ./heis8_move_pending.sh record    # same, then cancels exactly those pending tasks
#   Big Red 200:  DRY_RUN_SUBMIT=1 ./heis8_move_pending.sh submit    # print the sbatch lines
#                 ./heis8_move_pending.sh submit                     # resubmit them
# The list is kept in $BASE/moved_to_bigred.txt (on Slate, visible from both machines).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
BASE="${BASE:-/N/slate/$USER/PP-NQS/heis8-singlet}"
LIST="$BASE/moved_to_bigred.txt"
# array job : set : channel  (submission order of the campaign: cutoff w8, w6, w4, w0, then errors std, mix)
JOBS="${JOBS:-12725400:w8:xtx 12725401:w8:ztz 12725402:w6:xtx 12725403:w6:ztz 12725404:w4:xtx 12725405:w4:ztz
               12725408:std:xtx 12725409:std:ztz 12725410:mix:xtx 12725411:mix:ztz}"
case "${1:-}" in
record)
    : > "$LIST.new"
    for e in $JOBS; do
        id=${e%%:*}; rest=${e#*:}
        ids=$(squeue -h -r -j "$id" -t PD -o %K 2>/dev/null | sort -n | paste -sd, - || true)
        run=$(squeue -h -r -j "$id" -t R -o %i 2>/dev/null | head -n 1 || true)
        printf "%-9s %-10s pending: %s\n" "$id" "$rest" "${ids:-none}"
        if [ -n "$run" ]; then
            log=$(scontrol show job "$run" 2>/dev/null | sed -n 's/.*StdOut=\([^ ]*\).*/\1/p')
            [ -f "$log" ] && { grep -m1 "^HOST=" "$log" | sed 's/^/      /'; grep -m1 "^STARTED" "$log" | cut -c1-200 | sed 's/^/      /'; }
        fi
        [ -n "$ids" ] && echo "$id ${rest%%:*} ${rest##*:} $ids" >> "$LIST.new"
    done
    if [ "${CONFIRM:-0}" = 1 ]; then
        mv "$LIST.new" "$LIST"
        while read -r id set obs ids; do scancel "${id}_[$ids]" && echo "cancelled ${id}_[$ids]"; done < "$LIST"
        echo "saved $LIST — now run ./heis8_move_pending.sh submit on Big Red 200"
    else
        rm -f "$LIST.new"; echo; echo "check the RBM_FILE / OUTDIR / samples above; then CONFIRM=1 ./heis8_move_pending.sh record"
    fi ;;
submit)
    [ -f "$LIST" ] || { echo "no $LIST: run 'CONFIRM=1 ./heis8_move_pending.sh record' on Quartz first"; exit 1; }
    export ACCOUNT="${ACCOUNT:-r01859}" PART="${PART:-general}"
    while read -r id set obs ids; do
        echo; echo "######## $set $obs: tasks $ids (was Quartz array $id)"
        case "$set" in
            w8|w6|w4) COMPLEX=1 STEPS=cutoff TRUNCS="1e-6:${set#w}" OBSERVABLES="$obs" ARRAY="$ids" ./submit_heis8_singlet_campaign.sh ;;
            std|mix)  COMPLEX=1 STEPS=errors SETS="$set" N_SAMPLES="${ERR_SAMPLES:-10000}" OBSERVABLES="$obs" ARRAY="$ids" \
                      ./submit_heis8_singlet_campaign.sh ;;
        esac
    done < "$LIST" ;;
*) sed -n '2,15p' "$0"; exit 1 ;;
esac
