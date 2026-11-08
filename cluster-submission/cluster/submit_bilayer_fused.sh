#!/bin/bash
#
# PP-NQS campaign for the square-lattice Heisenberg BILAYER, L×L cells × 2 layers (N = 2L²), PBC in plane:
#   H = J Σ_⟨ij⟩,layer (XX+YY+ZZ) + J⊥ Σ_i (XX+YY+ZZ)_{i,1; i,2}   (Pauli units)
#   C_j(t) = ⟨ψ|σ_c(t) σ_j|ψ⟩ for every site j (both layers), then the two magnon bands from the
#   layer channels C_±(q,t) = C₁₁ ± C₁₂ (k_z = 0 / π) with PSD-Prony.
#
# Stages (STAGES, in order; each waits for the previous one of the same size):
#   train   symmetric RBM (train_rbm.jl, LATTICE=bilayer, SYMMETRIC=1)  -> bilayer_<L>x<L>_Jp<J⊥>/rbm_*.bin
#   check   independent fresh-sample energy, variance, and all-pairs S² acceptance check
#   fused   per truncation in TRUNCS and channel in OBSERVABLES ("xtx ztz"): one array of SAMPLE_N_CHUNKS tasks,
#           RESAMPLE=1
#           (fresh samples at every time: time-independent errors, needed for rank-2 PSD-Prony)
#   post    per truncation: combine chunks per channel, then bilayer_post.jl: in-layer D4 symmetrisation, C_iso,
#           C_±(q,t) on the full q grid, PSD-Prony ranks RANKS (poles + extended signals)
#
#   DRY_RUN_SUBMIT=1 ./submit_bilayer_fused.sh                              # print sbatch lines only
#   SIZES="8 10 12" PSD_PRONY_DIR=/path/PSD-Prony ./submit_bilayer_fused.sh  # the campaign
#   SIZES="8" STAGES="fused post" RBM_FILE_8X8=/path/rbm.bin ./submit_bilayer_fused.sh   # reuse an RBM
#   JPERP=2.0 ./submit_bilayer_fused.sh                                      # another coupling ratio

set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export NQS_CLUSTER_DIR
ACCOUNT="${ACCOUNT:-r01859}"
PART="${PART:-general}"
JULIAENV="${JULIAENV:-$(cd "$NQS_CLUSTER_DIR/../env" 2>/dev/null && pwd || true)}"
[ -f "$JULIAENV/Project.toml" ] || { echo "Set JULIAENV (default ../env; run ../env/setup_env.sh once)"; exit 1; }
export JULIAENV
BASE_DIR="${BASE_DIR:-${SCRATCH:-$HOME}/PP-NQS}"
PSD_PRONY_DIR="${PSD_PRONY_DIR:-$(cd "$NQS_CLUSTER_DIR/../psd_prony" 2>/dev/null && pwd || true)}"   # holds src/PSDProny.jl
SIZES="${SIZES:-8 10 12}"
STAGES="${STAGES:-train fused post}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"

# ---- physics
JPERP="${JPERP:-1.0}"                                 # J⊥/J (J = 1); ordered for J⊥ < 2.522 (QMC critical point)
SOURCE_SITE="${SOURCE_SITE:-1}"                       # cell (1,1), layer 1
# truncations "cutoff:max_weight" (max_weight 0 = coefficient cutoff only), or general specs joined by '+'
# (coeff=, weight=, xweight=, majorana=, damped=α:thr, xdamped=α:thr, adaptive=max:min, stochastic=ε, sample=n),
# e.g. TRUNCS="1e-6:8 coeff=1e-6+damped=0.3:1e-7"; each gets its own fused arrays + post
TRUNCS="${TRUNCS:-1e-6:0 1e-6:8 1e-8:6}"
MAX_TERMS="${MAX_TERMS:-3e8}"                         # a task stops cleanly (results kept) once |W| exceeds this
T_MAX="${T_MAX:-0.4}"
DT="${DT:-0.05}"
ALPHA="${ALPHA:-4}"                                   # hidden units per site (F = 2α filters per cell)
COMPLEX="${COMPLEX:-0}"
N_SAMPLES="${N_SAMPLES:-20000}"                      # per array task and per time (RESAMPLE=1)
SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-8}"
RESAMPLE="${RESAMPLE:-1}"
PSD_TMAX="${PSD_TMAX:-0.35}"
RANKS="${RANKS:-1,2}"
OBSERVABLES="${OBSERVABLES:-xtx ztz}"

# ---- per-size defaults (N = 2L²): train iters | train cpus mem time | fused cpus mem time
size_defaults() {
    case "$1" in
        8)  echo "1500 32 64G  48:00:00 32 128G 96:00:00" ;;
        10) echo "1500 48 96G  72:00:00 48 192G 96:00:00" ;;
        12) echo "1800 64 160G 96:00:00 64 256G 96:00:00" ;;
        *)  echo "1500 64 160G 96:00:00 64 256G 96:00:00" ;;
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
echo "PP-NQS bilayer campaign: L in [$SIZES], J⊥ = $JPERP, stages [$STAGES]"
echo "σ_${SOURCE_SITE}(t), t ≤ $T_MAX (dt $DT), truncations [cutoff:weight] [$TRUNCS], MAX_TERMS $MAX_TERMS"
echo "symmetric RBM α=$ALPHA, complex=$COMPLEX; $SAMPLE_N_CHUNKS tasks × $N_SAMPLES samples per time (RESAMPLE=$RESAMPLE); output under $BASE_DIR"
echo "============================================================"

for n in $SIZES; do
    read -r ITERS TCPU TMEM TTIME FCPU FMEM FTIME <<< "$(size_defaults "$n")"
    ITERS="${TRAIN_ITERS:-$ITERS}"
    FCPU="${FUSED_CPUS:-$FCPU}"; FMEM="${FUSED_MEM:-$FMEM}"; FTIME="${FUSED_TIME:-$FTIME}"
    DIR="$BASE_DIR/bilayer_${n}x${n}_Jp${JPERP}"; [ "$DRY_RUN_SUBMIT" = "1" ] || mkdir -p "$DIR/results" "$DIR/logs"
    rbm_var="RBM_FILE_${n}X${n}"
    ctag="$([ "$COMPLEX" = 1 ] && echo _c || true)"
    RBM="${!rbm_var:-$DIR/rbm_bilayer_${n}x${n}_Jp${JPERP}_alpha${ALPHA}${ctag}_sym.bin}"
    common=(LATTICE=bilayer LX="$n" LY="$n" NX="$n" NY="$n" J=1.0 JPERP="$JPERP" ALPHA="$ALPHA" COMPLEX="$COMPLEX" RBM_FILE="$RBM")
    echo; echo "---- bilayer ${n}x${n} (N = $((2 * n * n))), J⊥ = $JPERP: RBM $RBM | channels [$OBSERVABLES]"

    dep="${EXTRA_DEP:-}"
    if has_stage train; then
        train_resume="${RESUME:-1}"
        if [ -f "$RBM" ] && [ -z "${FORCE_TRAIN:-}" ]; then
            if rbm_valid "$RBM"; then
                echo "[train] validated $RBM, skipping (FORCE_TRAIN=1 to retrain)"
                train_resume=skip
            else
                echo "[train] $RBM contains NaN/Inf or is corrupt: scheduling a fresh retrain"
                train_resume=0
            fi
        else
            [ -n "${FORCE_TRAIN:-}" ] && train_resume="${RESUME:-0}"
        fi
        if [ "$train_resume" != skip ]; then
            j=$(export "${common[@]}" SYMMETRIC=1 ITERS="$ITERS" N_SAMPLES="${TRAIN_SAMPLES:-4000}" OUTDIR="$DIR" RESUME="$train_resume"; \
                submit sbatch --parsable -J "bl_train_${n}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$TCPU" --mem="$TMEM" \
                -t "$TTIME" --export=ALL -o "$DIR/logs/train_%j.out" "$NQS_CLUSTER_DIR/run_train_rbm.sh")
            echo "[train] -> $j"; dep="--dependency=afterok:$j"
        fi
    fi

    if has_stage check; then
        [ -f "$RBM" ] || { echo "missing spin-pure candidate $RBM"; exit 1; }
        chk="$DIR/check_${n}x${n}_a${ALPHA}${ctag}.txt"
        cmd="export PATH=\$HOME/.juliaup/bin:\$PATH; set -e; LATTICE=bilayer LX=$n LY=$n NX=$n NY=$n J=1.0 JPERP=$JPERP ALPHA=$ALPHA COMPLEX=$COMPLEX RBM_FILE=$RBM N_SAMPLES=${CHECK_SAMPLES:-20000} S2_SAMPLES=${S2_SAMPLES:-1000} S2_MAX=${S2_MAX:-0.05} OUT=$chk $JL --project=$JULIAENV -t ${CHECK_CPUS:-64} $NQS_CLUSTER_DIR/check_lattice_state.jl"
        cj=$(submit sbatch --parsable $dep -J "bl_check_${n}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"${CHECK_CPUS:-64}" \
             --mem="${CHECK_MEM:-128G}" -t "${CHECK_TIME:-12:00:00}" -o "$DIR/logs/check_%j.out" --wrap="$cmd")
        echo "[check] -> $cj; contractions run only after ACCEPTED"
        dep="--dependency=afterok:$cj"
    fi

    for tr in $TRUNCS; do
        pdep=""
        if [[ "$tr" == *=* ]]; then              # general spec, e.g. coeff=1e-6+weight=8+damped=0.3:1e-7
            spec="$tr"; cut=0; wmax=0; tpart="$(echo "$tr" | sed 's/=//g; s/+/_/g; s/:/x/g')"
        else                                      # legacy cutoff:max_weight
            spec=""; cut="${tr%%:*}"; wmax="${tr##*:}"; tpart="cut${cut}_w${wmax}"
        fi
        tag="bilayer_${n}x${n}_Jp${JPERP}_${tpart}_a${ALPHA}"
        echo "  -- truncation ${spec:-c=$cut, max weight $wmax (0 = none)}: tag $tag"
        fdeps=()
        if has_stage fused; then
            for obs in $OBSERVABLES; do
                fj=$(export "${common[@]}" OBSERVABLE="$obs" SOURCE_SITE="$SOURCE_SITE" PAULI_CUTOFF="$cut" TRUNCATION="$spec" \
                     WEIGHT_TRUNCATION="$wmax" MAX_TERMS="$MAX_TERMS" T_MAX="$T_MAX" DT="$DT" N_SAMPLES="$N_SAMPLES" RESAMPLE="$RESAMPLE" \
                     SAMPLE_N_CHUNKS="$SAMPLE_N_CHUNKS" OUTDIR="$DIR/results" RUN_LABEL="${obs}_${tag}"; \
                     submit sbatch --parsable $dep -J "bl_${obs}_${n}_${tpart}" -A "$ACCOUNT" -p "$PART" --array=1-"$SAMPLE_N_CHUNKS" \
                     -N1 -n1 -c"$FCPU" --mem="$FMEM" -t "$FTIME" --export=ALL -o "$DIR/logs/${obs}_${tpart}_%A_%a.out" \
                     "$NQS_CLUSTER_DIR/run_pp_nqs_fused.sh")
                echo "[fused $obs, $tpart] $SAMPLE_N_CHUNKS tasks -> $fj"; fdeps+=("$fj")
            done
            pdep="--dependency=afterok:$(IFS=:; echo "${fdeps[*]}")"
        fi

        if has_stage post; then
            R="$DIR/results"
            cmd="export PATH=\$HOME/.juliaup/bin:\$PATH; set -e"
            for obs in $OBSERVABLES; do
                cmd+="; $JL --project=$JULIAENV $NQS_CLUSTER_DIR/combine_nqs_corr.jl $R ${obs}_${tag}"
            done
            if [ -n "$PSD_PRONY_DIR" ]; then
                cmd+="; PSD_PRONY_DIR=$PSD_PRONY_DIR $JL --project=$JULIAENV $NQS_CLUSTER_DIR/bilayer_post.jl $R $tag PSD_TMAX=$PSD_TMAX RANKS=$RANKS"
            else
                echo "NOTE: PSD_PRONY_DIR not set: post writes C_iso and C_±(q,t) but no PSD-Prony fits"
                cmd+="; $JL --project=$JULIAENV $NQS_CLUSTER_DIR/bilayer_post.jl $R $tag PSD_TMAX=$PSD_TMAX RANKS=$RANKS"
            fi
            pj=$(submit sbatch --parsable ${pdep:-$dep} -J "bl_post_${n}_${tpart}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c4 --mem=16G -t 04:00:00 \
                 -o "$DIR/logs/post_${tpart}_%j.out" --wrap="$cmd")
            echo "[post $tpart] -> $pj"
        fi
    done
done
echo; echo "Done submitting. Watch with: squeue -u \$USER"
