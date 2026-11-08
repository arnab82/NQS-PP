#!/bin/bash
#
# PP-NQS campaign, fused route (no PP-MPS build, no trajectory CSV), for L×L PBC Heisenberg:
#   C_j(t) = ⟨ψ|X_c(t) X_j|ψ⟩ for every site j, then (optionally) S(q,ω) with PSD-Prony.
#
# Stages (STAGES, in order; each waits for the previous one of the same size):
#   train   symmetric RBM ground state (train_rbm.jl, SYMMETRIC=1)   -> <L>x<L>/rbm_<L>x<L>_alpha<α>_sym.bin
#   fused   one array per channel in OBSERVABLES (default "xtx ztz"), SAMPLE_N_CHUNKS tasks each
#   post    per channel: combine chunks + D4-symmetrise; then C_iso = (2 C^xx + C^zz)/3 (removes the
#           RBM's spin-rotation bias), and PSD-Prony on C_iso (if PSD_PRONY_DIR)
#
#   DRY_RUN_SUBMIT=1 ./submit_pp_nqs_fused.sh                          # print sbatch lines only
#   SIZES="8 10 12" ./submit_pp_nqs_fused.sh                           # the first campaign
#   SIZES="10" STAGES="fused post" RBM_FILE_10X10=/path/rbm.bin ./submit_pp_nqs_fused.sh   # reuse an RBM
#   STOP_AT=250 STAGES=train ./submit_24x24.sh      # staged training: stop at 250 (schedule of the full ITERS), evaluate with
#   python3 train_diagnostics.py <rbm>.log.csv --N 576 --out logs/train_<id>.out, then STOP_AT=500 ... resumes

set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export NQS_CLUSTER_DIR
ACCOUNT="${ACCOUNT:-r01859}"
PART="${PART:-general}"
JULIAENV="${JULIAENV:-$(cd "$NQS_CLUSTER_DIR/../env" 2>/dev/null && pwd || true)}"
[ -f "$JULIAENV/Project.toml" ] || { echo "Set JULIAENV (default ../env; run ../env/setup_env.sh once)"; exit 1; }
export JULIAENV
BASE_DIR="${BASE_DIR:-${SCRATCH:-$HOME}/PP-NQS}"
PSD_PRONY_DIR="${PSD_PRONY_DIR:-}"                    # PSD-Prony repo (with examples/bz_path_spectrum.jl), optional
SIZES="${SIZES:-8 10 12}"
STAGES="${STAGES:-train fused post}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"

# ---- physics (same truncation as the PP-MPS w6 runs by default)
SOURCE_SITE="${SOURCE_SITE:-1}"
PAULI_CUTOFF="${PAULI_CUTOFF:-1e-6}"
WEIGHT_TRUNCATION="${WEIGHT_TRUNCATION:-6}"
T_MAX="${T_MAX:-0.4}"
DT="${DT:-0.05}"
ALPHA="${ALPHA:-4}"
N_SAMPLES="${N_SAMPLES:-20000}"                      # per array task
SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-4}"              # tasks per size -> N_SAMPLES × SAMPLE_N_CHUNKS samples in total
RESAMPLE="${RESAMPLE:-1}"                             # 1 = fresh samples at every time (white noise in C(t); needed for rank ≥ 2 PSD-Prony)
PSD_TMAX="${PSD_TMAX:-0.35}"
PSD_RANK="${PSD_RANK:-1}"                             # PSD-Prony rank (rank ≠ 1 adds _r<rank> to the output names)
OBSERVABLES="${OBSERVABLES:-xtx ztz}"

# ---- per-size defaults: train iters | train cpus mem time | fused cpus mem time
size_defaults() {
    case "$1" in
        8)  echo "800  16 32G  24:00:00 32 64G  24:00:00" ;;
        10) echo "1000 32 64G  48:00:00 32 96G  24:00:00" ;;
        12) echo "1200 32 96G  48:00:00 48 128G 48:00:00" ;;
        14) echo "1400 48 128G 72:00:00 64 192G 72:00:00" ;;
        16) echo "1600 48 160G 96:00:00 64 220G 96:00:00" ;;
        18|20) echo "2000 64 200G 96:00:00 64 220G 96:00:00" ;;
        22|24) echo "2400 64 220G 96:00:00 64 220G 96:00:00" ;;
        26|28|30|32) echo "3000 64 220G 96:00:00 64 220G 96:00:00" ;;   # N ≤ 1024 (UInt1024 words); resubmit to resume training   # 24×24: Pauli sum ~ 10×10 size (light cone), ~30 GB at t = 0.4
        *)  echo "1000 32 64G  48:00:00 32 96G  24:00:00" ;;
    esac
}

has_stage() { case " $STAGES " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
submit() {
    echo "+ $*" >&2
    if [ "$DRY_RUN_SUBMIT" = "1" ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi
}
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
rbm_valid() { $JL --startup-file=no "$NQS_CLUSTER_DIR/check_rbm_file.jl" "$1" 0 >/dev/null 2>&1; }

echo "============================================================"
echo "PP-NQS fused campaign: sizes [$SIZES], stages [$STAGES]"
echo "X_${SOURCE_SITE}(t), t ≤ $T_MAX (dt $DT), cutoff $PAULI_CUTOFF, weight $WEIGHT_TRUNCATION"
echo "symmetric RBM α=$ALPHA; $SAMPLE_N_CHUNKS tasks × $N_SAMPLES samples (RESAMPLE=$RESAMPLE); output under $BASE_DIR"
echo "============================================================"

for n in $SIZES; do
    read -r ITERS TCPU TMEM TTIME FCPU FMEM FTIME <<< "$(size_defaults "$n")"
    ITERS="${TRAIN_ITERS:-$ITERS}"; FCPU="${FUSED_CPUS:-$FCPU}"; FMEM="${FUSED_MEM:-$FMEM}"; FTIME="${FUSED_TIME:-$FTIME}"
    TCPU="${TRAIN_CPUS:-$TCPU}"; TMEM="${TRAIN_MEM:-$TMEM}"; TTIME="${TRAIN_TIME:-$TTIME}"
    DIR="$BASE_DIR/${n}x${n}"; [ "$DRY_RUN_SUBMIT" = "1" ] || mkdir -p "$DIR/results" "$DIR/logs"
    rbm_var="RBM_FILE_${n}X${n}"
    RBM="${!rbm_var:-$DIR/rbm_${n}x${n}_alpha${ALPHA}_sym.bin}"
    tag="${n}x${n}_cut${PAULI_CUTOFF}_w${WEIGHT_TRUNCATION}_a${ALPHA}"
    common=(NX="$n" NY="$n" ALPHA="$ALPHA" RBM_FILE="$RBM")
    echo; echo "---- ${n}x${n}: RBM $RBM | channels [$OBSERVABLES] | tag $tag"
    [ "$n" -ge 14 ] && echo "NOTE: for L ≥ 14 restricting j to the D4 wedge (~8× cheaper contraction) is planned but not implemented yet."

    dep=""; [ -n "${EXTRA_DEP:-}" ] && dep="--dependency=$EXTRA_DEP"     # e.g. afterok:<training job>
    if has_stage train; then
        train_resume="${RESUME:-1}"
        if [ -f "$RBM" ] && [ -z "${FORCE_TRAIN:-}" ]; then
            target="${STOP_AT:-$ITERS}"
            done_it="$(sed -n 's/^TRAINED_ITERS=//p' "$RBM.meta" 2>/dev/null || true)"
            if rbm_valid "$RBM" && { [ -z "$done_it" ] || [ "$done_it" -ge "$target" ]; }; then
                echo "[train] validated $RBM (trained to ${done_it:-?} ≥ $target), skipping (FORCE_TRAIN=1 to retrain)"
                train_resume=skip
            elif rbm_valid "$RBM"; then
                echo "[train] $RBM trained to $done_it < $target: resuming from the checkpoint (staged training)"
                train_resume=1
            else
                echo "[train] $RBM contains NaN/Inf or is corrupt: scheduling a fresh retrain"
                train_resume=0
            fi
        else
            [ -n "${FORCE_TRAIN:-}" ] && train_resume="${RESUME:-0}"
        fi
        if [ "$train_resume" != skip ]; then
            j=$(export "${common[@]}" SYMMETRIC=1 ITERS="$ITERS" STOP_AT="${STOP_AT:-$ITERS}" N_SAMPLES="${TRAIN_SAMPLES:-4000}" OUTDIR="$DIR" RESUME="$train_resume" \
                  MAX_REVERTS="${MAX_REVERTS:-$([ "$n" -ge 16 ] && echo 100 || echo 20)}"; \
                submit sbatch --parsable -J "nqs_train_${n}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$TCPU" --mem="$TMEM" \
                -t "$TTIME" --export=ALL -o "$DIR/logs/train_%j.out" "$NQS_CLUSTER_DIR/run_train_rbm.sh")
            echo "[train] -> $j"; dep="--dependency=afterok:$j"
        fi
    fi

    fdeps=()
    if has_stage fused; then
        for obs in $OBSERVABLES; do
            fj=$(export "${common[@]}" OBSERVABLE="$obs" SOURCE_SITE="$SOURCE_SITE" PAULI_CUTOFF="$PAULI_CUTOFF" \
                 WEIGHT_TRUNCATION="$WEIGHT_TRUNCATION" T_MAX="$T_MAX" DT="$DT" N_SAMPLES="$N_SAMPLES" \
                 SAMPLE_N_CHUNKS="$SAMPLE_N_CHUNKS" RESAMPLE="$RESAMPLE" OUTDIR="$DIR/results" RUN_LABEL="${obs}_${tag}"; \
                 submit sbatch --parsable $dep -J "nqs_${obs}_${n}" -A "$ACCOUNT" -p "$PART" --array="${ARRAY:-1-$SAMPLE_N_CHUNKS}" \
                 -N1 -n1 -c"$FCPU" --mem="$FMEM" -t "$FTIME" --export=ALL -o "$DIR/logs/${obs}_%A_%a.out" \
                 "$NQS_CLUSTER_DIR/run_pp_nqs_fused.sh")
            echo "[fused $obs] $SAMPLE_N_CHUNKS tasks -> $fj"; fdeps+=("$fj")
        done
        dep="--dependency=afterok:$(IFS=:; echo "${fdeps[*]}")"
    fi

    if has_stage post; then
        R="$DIR/results"
        cmd="export PATH=\$HOME/.juliaup/bin:\$PATH; set -e"
        for obs in $OBSERVABLES; do
            cmd+="; $JL --project=$JULIAENV $NQS_CLUSTER_DIR/combine_nqs_corr.jl $R ${obs}_${tag}"
            cmd+="; python3 $NQS_CLUSTER_DIR/symmetrize_corr.py $R/nqs_corr_${obs}_${tag}_combined.csv $R/${obs}_${tag}_D4sym.csv --L $n"
        done
        specs=()
        case " $OBSERVABLES " in *" xtx "*) specs+=("$R/xtx_${tag}_D4sym.csv xtx") ;; esac
        if [[ " $OBSERVABLES " == *" xtx "* && " $OBSERVABLES " == *" ztz "* ]]; then
            cmd+="; python3 $NQS_CLUSTER_DIR/isotropic_corr.py $R/xtx_${tag}_D4sym.csv $R/ztz_${tag}_D4sym.csv $R/iso_${tag}_D4sym.csv"
            specs+=("$R/iso_${tag}_D4sym.csv iso")
        fi
        if [ -n "$PSD_PRONY_DIR" ]; then
            pts=$((n / 2 + 1))
            rtag=""; [ "$PSD_RANK" = "1" ] || rtag="_r$PSD_RANK"
            for sp in "${specs[@]}"; do
                read -r f o <<< "$sp"
                cmd+="; (cd $PSD_PRONY_DIR/examples && $JL --project=.. bz_path_spectrum.jl $f ${f%.csv}_bz_paper${rtag}.csv nx=$n ny=$n points=$pts rank=$PSD_RANK style=paper tmax=$PSD_TMAX source_site=$SOURCE_SITE observable=$o)"
            done
        fi
        pj=$(submit sbatch --parsable $dep -J "nqs_post_${n}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c4 --mem=16G -t 04:00:00 \
             -o "$DIR/logs/post_%j.out" --wrap="$cmd")
        echo "[post] -> $pj"
    fi
done
echo; echo "Done submitting. Watch with: squeue -u \$USER"
