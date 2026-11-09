#!/bin/bash
#
# Square bilayer (J⊥ = 1), singlet ground states: C4v-projected complex RBM, α = 8, spin penalty λ = 4, cold start.
# The same recipe as submit_j1j2_projected_large.sh. On 4×4 (laptop, vs our SSE QMC −3.222806):
#   real    α = 8, 600 its   independent check E/N −3.221132(17)  +0.052 %   var/N 0.088   ⟨S²⟩ 0.013(4)
#   complex α = 8, 100 its   sampled           E/N −3.22311(9)    −0.01 %    var/N 0.050   ⟨S²⟩ ≈ 0
# (the earlier bilayer penalty attempt failed because it was a 20-iteration warm start from the contaminated α = 4
#  state without projection). N = 2L².
#
#   L    N     N_SAMPLES (×2 late)   S2_SUBSET   ITERS   CPUs   est. s/iter (late)   est. total   memory
#   6     72    8000 (16000)          8000         2000     64     ~10                  ~5 h         < 3 GB
#   8    128   12000 (24000)          8000         2000     64     ~35                  ~15 h        < 5 GB
#   10   200   16000 (32000)          8000         2000     64     ~95                  ~40 h        < 8 GB
#   12   288   16000 (32000)          8000         2000     64     ~235                 ~100 h       < 15 GB
# (scaled from the J1–J2 kernel timings; the all-pairs S² grows as N³ and dominates at 10×10 and 12×12. TRAIN_CPUS=128
#  roughly halves the time.) Every size fits a 240 GB node.
#
# References, E/N in Pauli units (4 × S·S): our SSE QMC (NQS/bilayer_analysis/sse_bilayer.jl)
#   4×4 −3.2228056   8×8 −3.1545192   10×10 −3.1499052   12×12 −3.1481056   6×6: run sse_bilayer.jl 6 1.0 (pass E_REF6=…)
#
#   export ACCOUNT=<account> PART=general            # BILAYER_BASE_DIR (not BASE_DIR) defaults to /N/slate/$USER/PP-NQS/bilayer-projected
#   DRY_RUN_SUBMIT=1 ./submit_bilayer_projected_large.sh
#   ./submit_bilayer_projected_large.sh               # L = 6 8 10 12
#   SIZES="6 8" E_REF6=-3.18xxxx ./submit_bilayer_projected_large.sh
# 2026-11-09: ELOC_CLIP (default 5, local-energy clipping; 0 = off), RUN_TAG=<t> (output folder c<α>l<λ>_<t>; the old run
#   is left untouched), INIT_FROM_OLD=1 (with RUN_TAG: start from the untagged run's last checkpoint .cur, else its .sym).
# Optional: ALPHA, LAMBDA, COMPLEX (1), ITERS, NS, S2SUB, SEGMENTS, TRAIN_TIME, TRAIN_CPUS, TRAIN_MEM, JPERP (1).
# Output: $BASE_DIR/bilayer_<L>x<L>_Jp<J⊥>/c<α>l<λ>/ (rbm_*.sym/.bin/.irrep/.log.csv/.done, logs/, check.txt).
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
[ -n "${BASE_DIR:-}" ] && [ -z "${BILAYER_BASE_DIR:-}" ] && echo "note: ignoring BASE_DIR=$BASE_DIR (set BILAYER_BASE_DIR to change this script's folder)" >&2
BASE_DIR="${BILAYER_BASE_DIR:-/N/slate/$USER/PP-NQS/bilayer-projected}"   # own variable: a BASE_DIR exported for another system is ignored
SIZES="${SIZES:-6 8 10 12}"; JP="${JPERP:-1}"
A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"; CX="${COMPLEX:-1}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
eref() {
    [ "$JP" = 1 ] || { echo "nan none"; return; }
    case "$1" in
        4) echo "-3.2228056 our_SSE_QMC" ;; 8) echo "-3.1545192 our_SSE_QMC" ;; 10) echo "-3.1499052 our_SSE_QMC" ;;
        12) echo "-3.1481056 our_SSE_QMC" ;; 6) [ -n "${E_REF6:-}" ] && echo "$E_REF6 our_SSE_QMC" || echo "nan none" ;;
        *) echo "nan none" ;;
    esac
}
for L in $SIZES; do
    case "$L" in      # defaults: CPUs  mem  segment walltime  segments  samples  S² subset  iterations
        4)  c=32; m=16G; tt=12:00:00; sg=1; ns=2000;  s2=0;    it=600 ;;
        6)  c=64; m=32G; tt=24:00:00; sg=1; ns=8000;  s2=8000; it=2000 ;;
        8)  c=64; m=32G; tt=48:00:00; sg=2; ns=12000; s2=8000; it=2000 ;;
        10) c=64; m=64G; tt=48:00:00; sg=3; ns=16000; s2=8000; it=2000 ;;
        *)  c=64; m=64G; tt=48:00:00; sg=5; ns=16000; s2=8000; it=2000 ;;
    esac
    CPU_L="${TRAIN_CPUS:-$c}"; MEM_L="${TRAIN_MEM:-$m}"; TT="${TRAIN_TIME:-$tt}"; SEG="${SEGMENTS:-$sg}"
    NS_L="${NS:-$ns}"; S2_L="${S2SUB:-$s2}"; IT_L="${ITERS:-$it}"
    read -r E REFNAME <<< "$(eref "$L")"
    D="$BASE_DIR/bilayer_${L}x${L}_Jp${JP}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
    STEM="$D/rbm_bilayer_${L}x${L}_Jp${JP}_proj_a${A}_l${LAM}"
    INITARG=""
    if [ "${INIT_FROM_OLD:-0}" = 1 ] && [ -n "${RUN_TAG:-}" ]; then   # continue from the untagged run: its last checkpoint (.cur), else best (.sym)
        OLD="${D%_$RUN_TAG}/$(basename "$STEM")"
        # .cur is used only if it has the size of .sym (a full disk can truncate it)
        for x in "$OLD.cur" "$OLD.sym"; do [ -s "$x" ] && [ "$(stat -L -c %s "$x" 2>/dev/null || stat -L -f %z "$x")" = "$(stat -L -c %s "$OLD.sym" 2>/dev/null || stat -L -f %z "$OLD.sym")" ] && { [ "$DRY_RUN_SUBMIT" = 1 ] || cp "$x" "$D/init.sym"; INITARG="INIT_SYM=$D/init.sym "; echo "     init from $x"; break; }; done
    fi
    lat="LATTICE=bilayer LX=$L LY=$L JPERP=$JP COMPLEX=$CX ALPHA=$A"
    pre="export PATH=\$HOME/.juliaup/bin:\$PATH OPENBLAS_NUM_THREADS=$CPU_L OMP_NUM_THREADS=1; cd $D"
    train="$pre; $lat E_REF=$E S2_LAMBDA=$LAM S2_SUBSET=$S2_L N_SAMPLES=$NS_L ITERS=$IT_L ELOC_CLIP=${ELOC_CLIP:-5} ${INITARG}RESUME=1 OUT=$STEM"
    train+=" $JL --project=$JULIAENV -t $CPU_L $PKG/train_projected.jl"
    chk="$pre; $lat STEM=$STEM N_SAMPLES=100000 S2_SAMPLES=20000 E_REF=$E REF_NAME=$REFNAME"
    chk+=" $JL --project=$JULIAENV -t $CPU_L $PKG/check_projected.jl > $D/check.txt 2>&1;"
    chk+=" [ -f $STEM.done ] || echo 'WARNING: training not finished; checked the best parameters so far' >> $D/check.txt"
    echo; echo "---- bilayer ${L}x${L} J⊥=$JP: projected α=$A λ=$LAM complex=$CX, $NS_L samples (×2 late), S² subset $S2_L, $IT_L its,"
    echo "     $CPU_L CPUs, $MEM_L, $SEG × $TT; ref $E ($REFNAME)"
    dep=""; jobs=""
    for k in $(seq 1 "$SEG"); do
        j=$(submit sbatch --parsable ${dep:+--dependency=afterany:$dep} -J "bp_${L}_s$k" -A "$ACCOUNT" -p "$PART" \
                   -N1 -n1 -c"$CPU_L" --mem="$MEM_L" -t "$TT" -o "$D/logs/train_s${k}_%j.out" --wrap="$train")
        dep="$j"; jobs+=" $j"
    done
    cj=$(submit sbatch --parsable --dependency=afterany:"$dep" -J "bc_${L}" -A "$ACCOUNT" -p "$PART" -N1 -n1 \
                -c"$CPU_L" --mem="$MEM_L" -t 06:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
    echo "[train]$jobs   [check] $cj"
done
echo
echo "Progress:  tail -3 $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/rbm_*.log.csv      (iter,E,err,varE,acc,S2; E total, Pauli units)"
echo "Summary:   grep -h '^ROW\|ΔE\|S²' $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/check.txt"
