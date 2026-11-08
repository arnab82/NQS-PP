#!/bin/bash
#
# PP-NQS campaign for square PBC Heisenberg lattices: C_j(t) = ⟨ψ|X_c(t) X_j|ψ⟩ for every site j.
#
# Stages (STAGES, any subset, in order; later stages wait for earlier ones):
#   build    X_c(t) trajectory CSV, by the existing PP-MPS build job (run_build_afm_xt_csv.sh in
#            PP_MPS_SCRIPT_DIR). Skip it when the CSV already exists from the PP-MPS campaign:
#            PP-NQS then contracts exactly the same W(t) as PP-MPS.
#   train    RBM ground state (run_train_rbm.sh), one job per size.
#   corr     array over TIME_N_CHUNKS × SAMPLE_N_CHUNKS (run_nqs_corr.sh).
#   combine  pools the sample chunks (combine_nqs_corr.jl), after corr.
#
#   DRY_RUN_SUBMIT=1 ./submit_pp_nqs_campaign.sh        # print the sbatch commands only
#   SIZES="10 12" STAGES="train corr combine" ./submit_pp_nqs_campaign.sh

set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export NQS_CLUSTER_DIR

ACCOUNT="${ACCOUNT:-r01859}"
PART="${PART:-general}"
: "${JULIAENV:?Set JULIAENV (e.g. the PP-MPS project folder; NQS stages need only stdlib packages)}"
export JULIAENV
# folder with run_build_afm_xt_csv.sh (build stage only); defaults to the bundled ../pp_build
PP_MPS_SCRIPT_DIR="${PP_MPS_SCRIPT_DIR:-$(cd "$NQS_CLUSTER_DIR/../pp_build" 2>/dev/null && pwd || true)}"

SIZES="${SIZES:-10}"
STAGES="${STAGES:-train corr combine}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"

# ---- physics / truncation (must match the PP-MPS build when reusing its CSV)
T_MAX="${T_MAX:-0.5}"
DT="${DT:-0.05}"
SOURCE_SITE="${SOURCE_SITE:-1}"
PAULI_TRUNCATION_MODE="${PAULI_TRUNCATION_MODE:-coeff_weight}"
PAULI_CUTOFF="${PAULI_CUTOFF:-1e-6}"
WEIGHT_TRUNCATION="${WEIGHT_TRUNCATION:-6}"
PAULI_CUTOFF_LABEL="${PAULI_CUTOFF_LABEL:-1e-6_w6}"

# ---- NQS
ALPHA="${ALPHA:-2}"
TRAIN_ITERS="${TRAIN_ITERS:-2000}"
TRAIN_SAMPLES="${TRAIN_SAMPLES:-4000}"
N_SAMPLES="${N_SAMPLES:-20000}"                       # per corr task
TIME_N_CHUNKS="${TIME_N_CHUNKS:-$(awk -v t="$T_MAX" -v d="$DT" 'BEGIN{printf "%d", t/d + 1.5}')}"  # one task per t
SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-1}"

# ---- resources
TRAIN_CPUS="${TRAIN_CPUS:-16}";  TRAIN_MEM="${TRAIN_MEM:-64G}";  TRAIN_TIME="${TRAIN_TIME:-48:00:00}"
CORR_CPUS="${CORR_CPUS:-16}";    CORR_MEM="${CORR_MEM:-96G}";    CORR_TIME="${CORR_TIME:-24:00:00}"
BUILD_CPUS="${BUILD_CPUS:-16}";  BUILD_MEM="${BUILD_MEM:-240G}"; BUILD_TIME="${BUILD_TIME:-48:00:00}"

has_stage() { case " $STAGES " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
submit() {
    echo "+ $*" >&2
    if [ "$DRY_RUN_SUBMIT" = "1" ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi
}
data_dir_for_size() {        # same default as the PP-MPS campaign, so its CSVs are found
    local n="$1" env_name="PP_MPS_DIR_${1}X${1}"
    if [ -n "${!env_name:-}" ]; then printf "%s" "${!env_name}"
    elif [ -d "/N/slate/abachhar" ]; then printf "/N/slate/abachhar/PP-MPS-%sx%s" "$n" "$n"
    else printf "%s/generated_campaign/%sx%s" "$NQS_CLUSTER_DIR" "$n" "$n"; fi
}

echo "============================================================"
echo "PP-NQS campaign: sizes [$SIZES], stages [$STAGES], t ≤ $T_MAX (dt $DT), X_$SOURCE_SITE(t)"
echo "truncation $PAULI_TRUNCATION_MODE cutoff $PAULI_CUTOFF weight $WEIGHT_TRUNCATION (label $PAULI_CUTOFF_LABEL)"
echo "RBM α=$ALPHA; corr array = $TIME_N_CHUNKS time chunks × $SAMPLE_N_CHUNKS sample chunks × $N_SAMPLES samples"
echo "============================================================"

for n in $SIZES; do
    N=$((n * n))
    DATA_DIR="$(data_dir_for_size "$n")"
    NQS_DIR="${NQS_BASE_DIR:-$DATA_DIR}/nqs"          # per size; NQS_BASE_DIR overrides the parent
    [ "$DRY_RUN_SUBMIT" = "1" ] || mkdir -p "$NQS_DIR/results"
    export NX="$n" NY="$n" L="$N" SOURCE_SITE T_MAX DT ALPHA
    # per-size overrides for existing files: PAULI_CSV_10X10=..., RBM_FILE_10X10=...
    csv_var="PAULI_CSV_${n}X${n}"; rbm_var="RBM_FILE_${n}X${n}"
    export PAULI_CSV="${!csv_var:-$DATA_DIR/xt_evolution_${n}x${n}_N${N}_cut${PAULI_CUTOFF_LABEL}.csv}"
    export RBM_FILE="${!rbm_var:-$NQS_DIR/rbm_${n}x${n}_alpha${ALPHA}.bin}"
    RUN_LABEL="xtx_${n}x${n}_cut${PAULI_CUTOFF_LABEL}_alpha${ALPHA}"
    echo; echo "---- ${n}x${n}: data $DATA_DIR | CSV $(basename "$PAULI_CSV") | RBM $(basename "$RBM_FILE")"

    deps=()
    if has_stage build; then
        [ -f "$PP_MPS_SCRIPT_DIR/run_build_afm_xt_csv.sh" ] || { echo "build stage needs PP_MPS_SCRIPT_DIR with run_build_afm_xt_csv.sh"; exit 1; }
        build_job=$(AFM_CLIP_SCRIPT_DIR="$PP_MPS_SCRIPT_DIR" PP_MPS_DIR="$DATA_DIR" AFM_CLIP_DATA_DIR="$DATA_DIR" \
            PAULI_CUTOFF_LABEL="$PAULI_CUTOFF_LABEL" INITIAL_PAULI=X PERIODIC=1 \
            submit sbatch --parsable -J "xt_${n}x${n}_${PAULI_CUTOFF_LABEL}" -A "$ACCOUNT" -p "$PART" \
            -N1 -n1 -c"$BUILD_CPUS" --mem="$BUILD_MEM" -t "$BUILD_TIME" --export=ALL \
            "$PP_MPS_SCRIPT_DIR/run_build_afm_xt_csv.sh" "$PAULI_CUTOFF" "$WEIGHT_TRUNCATION" X "$PAULI_TRUNCATION_MODE" 0.0)
        echo "[build] -> $build_job"; deps+=("afterok:$build_job")
    elif has_stage corr && [ "$DRY_RUN_SUBMIT" != "1" ] && [ ! -f "$PAULI_CSV" ]; then
        echo "WARNING: $PAULI_CSV does not exist yet and the build stage is not selected."
    fi

    if has_stage train; then
        train_job=$(OUTDIR="$NQS_DIR" ITERS="$TRAIN_ITERS" N_SAMPLES="$TRAIN_SAMPLES" \
            submit sbatch --parsable -J "nqs_train_${n}x${n}_a${ALPHA}" -A "$ACCOUNT" -p "$PART" \
            -N1 -n1 -c"$TRAIN_CPUS" --mem="$TRAIN_MEM" -t "$TRAIN_TIME" --export=ALL \
            -o "$NQS_DIR/train_${n}x${n}_a${ALPHA}_%j.out" "$NQS_CLUSTER_DIR/run_train_rbm.sh")
        echo "[train] -> $train_job"; deps+=("afterok:$train_job")
    fi

    corr_job=""
    if has_stage corr; then
        ntasks=$((TIME_N_CHUNKS * SAMPLE_N_CHUNKS))
        depflag=(); [ ${#deps[@]} -gt 0 ] && depflag=(--dependency="$(IFS=,; echo "${deps[*]}")")
        corr_job=$(OUTDIR="$NQS_DIR/results" RUN_LABEL="$RUN_LABEL" N_SAMPLES="$N_SAMPLES" \
            TIME_N_CHUNKS="$TIME_N_CHUNKS" SAMPLE_N_CHUNKS="$SAMPLE_N_CHUNKS" TIME_MIN=0 TIME_MAX="$T_MAX" \
            submit sbatch --parsable "${depflag[@]}" -J "nqs_corr_${n}x${n}_${PAULI_CUTOFF_LABEL}" \
            -A "$ACCOUNT" -p "$PART" --array=1-"$ntasks" -N1 -n1 -c"$CORR_CPUS" --mem="$CORR_MEM" -t "$CORR_TIME" \
            --export=ALL -o "$NQS_DIR/corr_${RUN_LABEL}_%A_%a.out" "$NQS_CLUSTER_DIR/run_nqs_corr.sh")
        echo "[corr] $ntasks tasks -> $corr_job"
    fi

    if has_stage combine; then
        depflag=(); [ -n "$corr_job" ] && depflag=(--dependency="afterok:$corr_job")
        if julia +1.11 --version >/dev/null 2>&1; then jl="julia +1.11"; else jl="julia"; fi
        comb_job=$(submit sbatch --parsable "${depflag[@]}" -J "nqs_comb_${n}x${n}" -A "$ACCOUNT" -p "$PART" \
            -N1 -n1 -c1 --mem=8G -t 01:00:00 -o "$NQS_DIR/combine_${RUN_LABEL}_%j.out" \
            --wrap="export PATH=\$HOME/.juliaup/bin:\$PATH; $jl --project=$JULIAENV $NQS_CLUSTER_DIR/combine_nqs_corr.jl $NQS_DIR/results $RUN_LABEL")
        echo "[combine] -> $comb_job"
    fi
done
echo; echo "Done submitting. Watch with: squeue -u \$USER"
