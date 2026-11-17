#!/bin/bash
# Shared stages of the projected-state dynamics scripts (sourced by submit_j1j2_projected_dynamics.sh and
# submit_bilayer_projected_dynamics.sh). Not run directly.
#
#   prop      one job per (run, channel): pp_propagate_save.jl writes W(t) after every step and a DONE marker, to
#             /N/scratch/$USER/PP-NQS/<run>/W (W_ROOT overrides), or to <run>/W if that already exists.
#             It does not need the trained state, so it can run while the training is still going.
#   contract  array of sample chunks: pp_nqs_fused.jl with W_DIR reads each saved W(t) and only contracts.
#             Submitted only for states whose training is finished (<stem>.done), unless EXTRA_DEP is given; waits for
#             the propagation job when it is queued on the same machine, otherwise needs the DONE marker (Slate is shared,
#             so propagation on Quartz and contraction on Big Red 200 work: run STAGE=contract after the marker appears).
#   post      combine the chunks into results/ (Slate). The saved W(t) stay on scratch (purged after 30 days); DELETE_W=1
#             deletes them after a successful combine.
STAGE="${STAGE:-prop contract}"
has_stage() { case " $STAGE " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
queued_id() { [ "$DRY_RUN_SUBMIT" = 1 ] && return 0; squeue -h -u "$USER" -n "$1" -o %i 2>/dev/null | head -n 1; }

# submit_dyn_run <L> <cut> <w> <tmax> <run dir D> <state stem> <tag> <lattice env> \
#                <prop cpus> <prop mem> <prop time> <max terms> <chunks> <samples> <cpus> <mem> <time> <alpha> <complex> \
#                [<name of the training's check job>]   (the contract stage chains to it automatically while training runs)
# MAX_TERMS for a memory request (GB) on N qubits, from measured RSS per term (230–300 B for N ≤ 128,
# ~420 B for N ≤ 256, ~1160 B for N ≤ 512), with 15 % margin
maxterms_for() { local g=${1%G} n=$2 b=1200; [ "$n" -le 256 ] && b=450; [ "$n" -le 128 ] && b=300; echo $(( g * 850000000 / b )); }

submit_dyn_run() {
    local L=$1 CUT=$2 W=$3 TMAX=$4 D=$5 STEM=$6 TAG=$7 LATENV=$8 PCPU=$9 PMEM=${10} PTT=${11} MAXT=${12}
    local NCH=${13} NS=${14} CPU=${15} MEM=${16} TT=${17} A=${18} CX=${19}
    local WD="$D/dyn_cut${CUT}_w${W}"; local R="$WD/results"
    # Saved W(t) go to scratch (tens of GB per run; Slate quota is 800 GB): W_ROOT/<run path below /N/slate/$USER/PP-NQS>/W.
    # A run that already has <run>/W (a folder, or a symlink left by moving it to scratch) keeps using it.
    local WROOT="${W_ROOT:-/N/scratch/$USER/PP-NQS}" rel="${WD#/N/slate/$USER/PP-NQS/}" WDIR
    local oldWD="${WD/_${RUN_TAG:-@none@}\/dyn_//dyn_}"            # RUN_TAG runs reuse the untagged run's W(t) (state-independent)
    # REUSE_W=0: do not reuse it (e.g. a longer t_max: W labels do not contain t_max and propagation is not resumed)
    if [ -e "$WD/W" ]; then WDIR="$WD/W"
    elif [ "${REUSE_W:-1}" = 1 ] && [ -n "${RUN_TAG:-}" ] && [ "$oldWD" != "$WD" ] && [ -e "$oldWD/W" ]; then WDIR="$oldWD/W"
    else WDIR="$WROOT/${rel#/}/W"; fi
    [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$R" "$WD/logs" "$WDIR"
    local ARR="${ARRAY:-1-$NCH}" pre="export PATH=\$HOME/.juliaup/bin:\$PATH OMP_NUM_THREADS=1"
    # extra chunks (ARRAY=25-72 …) need SAMPLE_N_CHUNKS ≥ the highest task id (it is only a bound; seeds come from the id)
    local amax; amax=$(echo "${ARR%%%*}" | tr -c '0-9' ' ' | tr ' ' '\n' | sort -n | tail -1); [ "${amax:-0}" -gt "$NCH" ] && NCH=$amax
    echo; echo "---- $TAG: $CUT + w$W, t ≤ $TMAX"
    local cjobs=() obs label pj cj dep
    for obs in $OBSERVABLES; do
        label="${obs}_${TAG}"; pj=""
        if has_stage prop; then
            if [ -f "$WDIR/DONE_$label" ]; then echo "[prop $obs] already propagated (DONE_$label)"
            elif [ -n "$(queued_id "pp_$label")" ] && [ "$DRY_RUN_SUBMIT" != 1 ]; then pj=$(queued_id "pp_$label"); echo "[prop $obs] already queued: $pj"
            else
                pj=$(submit sbatch --parsable -J "pp_$label" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$PCPU" --mem="$PMEM" -t "$PTT" \
                        -o "$WD/logs/prop_${obs}_%j.out" \
                        --wrap="$pre; export $LATENV OBSERVABLE=$obs SOURCE_SITE=1 PAULI_CUTOFF=$CUT WEIGHT_TRUNCATION=$W T_MAX=$TMAX DT=0.05 MAX_TERMS=$MAXT W_DIR=$WDIR RUN_LABEL=$label; $JL --project=$JULIAENV -t $PCPU $NQS_CLUSTER_DIR/pp_propagate_save.jl")
                echo "[prop $obs] $PCPU CPUs $PMEM $PTT -> $pj"
            fi
        fi
        if has_stage contract; then
            # FORCE_SUBMIT=1: submit even if a job of this name is listed (e.g. a task stuck in CG that cannot be cancelled)
            if [ "$DRY_RUN_SUBMIT" != 1 ] && [ "${FORCE_SUBMIT:-0}" != 1 ] && [ -n "$(queued_id "pc_$label")" ]; then   # rerunning is safe
                echo "[contract $obs] already queued: $(queued_id "pc_$label") (not submitted again)"; continue
            fi
            local xdep="${EXTRA_DEP:-}" cid
            if [ ! -f "$STEM.done" ] && [ -z "$xdep" ] && [ -n "${20:-}" ]; then          # training running: chain to its check
                cid=$(queued_id "${20}"); [ -n "$cid" ] && xdep="afterok:$cid"
            fi
            if [ ! -f "$STEM.done" ] && [ -z "$xdep" ] && [ "$DRY_RUN_SUBMIT" != 1 ]; then
                echo "[contract $obs] skipped: the state is not finished ($STEM.done missing) and no check job ${20:-} is queued; rerun later"; continue
            fi
            dep=""
            if [ ! -f "$WDIR/DONE_$label" ]; then
                [ -z "$pj" ] && pj=$(queued_id "pp_$label")
                if [ -n "$pj" ]; then dep="afterany:$pj"
                elif [ -f "$WDIR/W_${label}_t0.bin" ]; then      # propagation ended without its marker (memory/walltime)
                    echo "[contract $obs] propagation ended early (no DONE marker): contracting the saved steps $(ls "$WDIR" | grep -c "^W_${label}_t") files"
                elif [ "$DRY_RUN_SUBMIT" != 1 ]; then
                    echo "[contract $obs] skipped: no finished or queued propagation for $label (run STAGE=prop first, on the 500 GB machine)"; continue
                fi
            fi
            [ -n "$xdep" ] && dep="${dep:+$dep,}$xdep"
            cj=$(export $LATENV NX="$L" ALPHA="$A" COMPLEX="$CX" PROJECTED=1 PROJ_FAST=1 RBM_FILE="$STEM.bin" REQUIRE_FILE="$STEM.done" \
                        OBSERVABLE="$obs" SOURCE_SITE=1 PAULI_CUTOFF="$CUT" WEIGHT_TRUNCATION="$W" T_MAX="$TMAX" DT=0.05 \
                        N_SAMPLES="$NS" SAMPLE_N_CHUNKS="$NCH" RESAMPLE=1 NCHAINS="$CPU" MAX_TERMS=0 W_DIR="$WDIR" W_LABEL="$label" \
                        OUTDIR="$R" RUN_LABEL="$label"; \
                 submit sbatch --parsable ${dep:+--dependency=$dep} -J "pc_$label" -A "$ACCOUNT" -p "$PART" --array="$ARR" \
                        -N1 -n1 -c"$CPU" --mem="$MEM" -t "$TT" --export=ALL -o "$WD/logs/${obs}_%A_%a.out" "$NQS_CLUSTER_DIR/run_pp_nqs_fused.sh")
            echo "[contract $obs] array $ARR × $NS samples, $CPU CPUs $MEM $TT ${dep:+(after $dep)} -> $cj"; cjobs+=("$cj")
        fi
    done
    if has_stage contract && [ ${#cjobs[@]} -gt 0 ]; then
        local post="export PATH=\$HOME/.juliaup/bin:\$PATH"
        for obs in $OBSERVABLES; do post+=" && $JL --project=$JULIAENV $NQS_CLUSTER_DIR/combine_nqs_corr.jl $R ${obs}_${TAG}"; done
        # W(t) is kept (it lives on scratch, purged after 30 days): post runs afterany, so it also runs when chunks failed,
        # and deleting W then would force a new propagation. DELETE_W=1 restores the old delete after a successful combine.
        [ "${DELETE_W:-0}" = 1 ] && post+=" && rm -f $WDIR/W_*_t*.bin"
        local pp; pp=$(submit sbatch --parsable --dependency=afterany:"$(IFS=:; echo "${cjobs[*]}")" -J "po_$TAG" -A "$ACCOUNT" -p "$PART" \
                    -N1 -n1 -c2 --mem=16G -t 02:00:00 -o "$WD/logs/post_%j.out" --wrap="$post")
        echo "[post] combine$([ "${DELETE_W:-0}" = 1 ] && echo ' + delete saved W(t)') -> $pp"
    fi
}
