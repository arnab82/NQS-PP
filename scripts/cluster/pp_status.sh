#!/bin/bash
# pp_status.sh -- one-shot status of all PP-NQS jobs and runs (Big Red 200 / Quartz). Prints three sections:
#   1. queued/running jobs: full name, state, time, and the run folder (from the job's output path)
#   2. jobs that ended badly since SINCE (default: yesterday): state per job name, with the last line of one log each
#   3. every training run: DONE or not, last iteration (E/N Pauli, ⟨S²⟩) and the check (ΔE, robust ΔE, ⟨S²⟩)
#   4. every dynamics run (dyn_cut*, long_t*): propagation reached t (|W|, done or not), contraction tasks done / total
#      and the t they reached (min–max), combined file present, PP-QMC chunks (qmc_results/)
#   bash pp_status.sh                 # all sections
#   bash pp_status.sh 4               # dynamics progress only (FILTER=<text> keeps matching run paths, e.g. FILTER=6x6)
#   SINCE=2026-11-09 bash pp_status.sh 2
set -uo pipefail
SINCE="${SINCE:-$(date -d yesterday +%F 2>/dev/null || date -v-1d +%F)}"
BASE="${BASE:-/N/slate/$USER/PP-NQS}"
want() { [ -z "${1:-}" ] || [ "$1" = "$2" ]; }

if want "${1:-}" 1; then
    echo "==== 1. queue (state, elapsed, name, run folder)"
    squeue -u "$USER" -h -o "%i|%j|%T|%M" | while IFS='|' read -r id name st el; do
        base=${id%%_*}
        out=$(scontrol show job "$base" 2>/dev/null | grep -o 'StdOut=[^ ]*' | head -1 | cut -d= -f2)
        dir=$(dirname "$(dirname "$out")"); dir=${dir#"$BASE"/}
        printf "%-9s %-10s %-48s %s\n" "$st" "$el" "$name" "$dir"
    done | sort -k1,1r -k3,3 | awk '{k=$1" "$3; n[k]++; if (n[k]==1) line[k]=$0} END {for (k in line) print line[k] (n[k]>1 ? "   (+" n[k]-1 " more tasks)" : "")}' | sort
fi

if want "${1:-}" 2; then
    echo; echo "==== 2. ended badly since $SINCE (FAILED / TIMEOUT / OUT_OF_MEMORY / NODE_FAIL / CANCELLED)"
    sacct -S "$SINCE" -E now -X -n -P --format=JobID,JobName,State | awk -F'|' '$3 !~ /COMPLETED|RUNNING|PENDING/' |
        awk -F'|' '{split($1, a, "_"); key=$2" "$3; n[key]++; id[key]=a[1]; t[key]=$1} END {for (k in n) print n[k], k, t[k]}' |
        sort -k2,2 | while read -r cnt name state ex; do
            base=${ex%%_*}; task=${ex#*_}; [ "$task" = "$ex" ] && task=""
            log=$(find "$BASE" -path '*logs*' -name "*${base}*${task:+_$task}.out" 2>/dev/null | head -1)
            last=$([ -n "$log" ] && grep -v '^\s*$' "$log" | grep -iE 'error|exceed|killed|cancel|oom|not found|require' | tail -1 | cut -c1-110)
            printf "%4d × %-12s %-48s e.g. %s\n" "$cnt" "$state" "$name" "$ex"
            [ -n "$last" ] && echo "            last error: $last"
        done
fi

if want "${1:-}" 3; then
    echo; echo "==== 3. training runs (Pauli units: E/N; S·S = E/4)"
    for d in "$BASE"/{square,j1j2,bilayer,triangular}-projected/*/c*; do
        f=$(ls "$d"/rbm_*.log.csv 2>/dev/null | head -1); [ -n "$f" ] || continue
        st=$(ls "$d"/*.done >/dev/null 2>&1 && echo DONE || echo training)
        L=$(echo "$d" | grep -oE '[0-9]+x' | head -1 | tr -d x); N=$((L * L)); case $d in *bilayer*) N=$((2 * N)) ;; esac
        last=$(tail -1 "$f" | awk -F, -v N=$N '{printf "it %5d  E/N %9.5f  S2 %6.3f", $1, $2/N, $6}')
        printf "%-44s %-8s %s\n" "${d#"$BASE"/}" "$st" "$last"
        [ -f "$d/check.txt" ] && grep -hE 'ΔE/\|E\| =|robust ΔE|⟨S²⟩ =|WARNING' "$d/check.txt" | sed 's/^ */      check: /'
    done
fi

if want "${1:-}" 4; then
    echo; echo "==== 4. dynamics progress (prop: last t written, |W|; contract: tasks at the final t / tasks started, last t min–max)"
    WROOT="${W_ROOT:-/N/scratch/$USER/PP-NQS}"
    lastt() { awk -F, 'NR > 1 && $1 != "" {t = $1} END {printf "%.2f", (t == "" ? -1 : t)}' "$1"; }    # last time in a CSV
    chunks() {   # chunks <glob prefix> -> "n_done/n_started, t min–max"
        local fs=( $1 ) ts=() f; [ -e "${fs[0]}" ] || { echo "none"; return; }
        for f in "${fs[@]}"; do ts+=("$(lastt "$f")"); done
        printf '%s\n' "${ts[@]}" | sort -n | awk -v n=${#fs[@]} '{t[NR] = $1} END {m = t[NR]; k = 0; for (i = 1; i <= NR; i++) if (t[i] == m) k++;
            e = 0; for (i = 1; i <= NR; i++) if (t[i] < 0) e++;
            printf "%d/%d started tasks at t = %s (slowest %s%s)", k, n, m, (t[1] < 0 ? "none yet" : t[1]), (e ? ", " e " with no time step" : "")}'
    }
    find "$BASE" -maxdepth 5 -type d \( -name 'dyn_cut*' -o -path '*long_t*/cut*' \) ! -name logs 2>/dev/null | sort | while read -r WD; do
        [ -n "${FILTER:-}" ] && [[ "$WD" != *"$FILTER"* ]] && continue
        echo "${WD#"$BASE"/}"
        if [[ "$WD" == *long_t* ]]; then          # exact-dimer long runs: one CSV per channel
            for f in "$WD"/dimer_exact_*.csv; do [ -e "$f" ] || continue
                printf "    %-6s t = %s  |W| %s\n" "$(basename "${f##*_}" .csv)" "$(lastt "$f")" "$(tail -1 "$f" | awk -F, '{print $7"/"$8}')"; done
            continue
        fi
        if [ -e "$WD/W" ]; then WDIR="$WD/W"; else WDIR="$WROOT/${WD#/N/slate/$USER/PP-NQS/}/W"; fi
        labels=$( (ls "$WDIR"/propagate_*.csv 2>/dev/null | sed 's|.*/propagate_||; s|\.csv$||'; \
                   ls "$WD"/results/nqs_corr_*_t1_s*.csv 2>/dev/null | sed 's|.*/nqs_corr_||; s|_t1_s[0-9]*\.csv$||') | sort -u)
        for lab in $labels; do
            pf="$WDIR/propagate_$lab.csv"
            if [ -f "$pf" ]; then
                ps="t = $(lastt "$pf"), |W| $(tail -1 "$pf" | cut -d, -f2)"; [ -f "$WDIR/DONE_$lab" ] && ps="$ps done" || ps="$ps (not done)"
            else ps="no log (W elsewhere?)"; fi
            cs=$(chunks "$WD/results/nqs_corr_${lab}_t1_s*.csv"); [ -f "$WD/results/nqs_corr_${lab}_combined.csv" ] && cs="$cs, combined"
            printf "    %-42s prop %-34s contract %s\n" "${lab:0:42}" "$ps" "$cs"
            [ -d "$WD/qmc_results" ] && printf "    %-42s PP-QMC   %s\n" "" "$(chunks "$WD/qmc_results/nqs_corr_${lab}_vbqmc_t1_s*.csv")"
        done
    done
fi
