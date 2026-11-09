#!/bin/bash
#
# Square Heisenberg L×L, large clusters: C4v-projected complex RBM (train_projected.jl, LATTICE=square), α = 8, spin
# penalty λ = 4, with the two 2026-11-09 additions:
#   ELOC_CLIP=5   local energies further than 5 × mean|E_loc − median| from the median are capped in the minSR force and in
#                 the revert / best-state decisions (the 12×12 run had E ~ 1e15 spikes from samples near zeros of the
#                 complex RBM); the logged E is always the unclipped estimator. Steps with |E| > 3 Σ|J| are reverted.
#   INIT_SYM_<L>  optional warm start from a trained smaller even L′, embedded by minimum-image displacement. NOT
#                 recommended: tested 2026-11-09, 6×6 → 10×10 gives E/N = +0.54 and ⟨S²⟩ = 41 at the first iteration (a cold
#                 start gives −2.02): the complex filters carry size-specific long-range phases. Default: cold start.
#
#   L    N_SAMPLES (×2 after 60 %)  S2_SUBSET  ITERS  CPUs  mem    segment  segments
#   10   12000                      8000       3000   64    32G    48 h     3
#   12   16000                      8000       3000   64    96G    48 h     4
#   16    8000                      2000       2400  128   200G    96 h     5      (fewer samples: cost per iteration)
#
# References, E/N in Pauli units (H = Σ J (XX+YY+ZZ) = 4 × S·S): 6×6 −2.715488 (Schulz–Ziman–Poilblanc 1996, exact);
# 8×8 −2.693948, 10×10 −2.686196, 12×12 −2.682740 (Sandvik 1997, QMC); 16×16 none (variance and ⟨S²⟩ only).
#
#   export ACCOUNT=r01859 PART=general        # SQUARE_BASE_DIR defaults to /N/slate/$USER/PP-NQS/square-projected
#   DRY_RUN_SUBMIT=1 SIZES="12 16" ./submit_square_projected.sh
#   SIZES=12 ./submit_square_projected.sh                                   # 12×12 from scratch with ELOC_CLIP
#   SIZES=16 ./submit_square_projected.sh                                   # 16×16, cold start (est. ~25 s/iteration)
# Optional: ALPHA, LAMBDA, ITERS, NS, S2SUB, SEGMENTS, TRAIN_TIME, TRAIN_CPUS, TRAIN_MEM, ELOC_CLIP (0 = off), ETA,
#           DIAG_SHIFT, RUN_TAG (output subfolder suffix, default v2 so existing runs are never resumed or overwritten).
# Output: $BASE_DIR/square_<L>x<L>/c<α>l<λ>_<RUN_TAG>/ (rbm_*.sym/.bin/.irrep/.log.csv, logs/, check.txt).
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
BASE_DIR="${SQUARE_BASE_DIR:-/N/slate/$USER/PP-NQS/square-projected}"
SIZES="${SIZES:-12 16}"; A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"; TAG="${RUN_TAG:-v2}"; CLIP="${ELOC_CLIP:-5}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
[ -f "$PKG/train_projected.jl" ] || { echo "train_projected.jl not found in $PKG"; exit 1; }
grep -q ELOC_CLIP "$PKG/train_projected.jl" || { echo "$PKG/train_projected.jl is the old version (no ELOC_CLIP): upload the new one"; exit 1; }
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
eref() { case "$1" in 6) echo "-2.715488 Schulz-Ziman-Poilblanc_1996" ;; 8) echo "-2.693948 Sandvik_1997" ;;
                      10) echo "-2.686196 Sandvik_1997" ;; 12) echo "-2.682740 Sandvik_1997" ;; *) echo "nan none" ;; esac; }
for L in $SIZES; do
    case "$L" in      # CPUs mem segment-walltime segments samples S²-subset iterations
        10) c=64;  m=32G;  tt=48:00:00; sg=3; ns=12000; s2=8000; it=3000 ;;
        12) c=64;  m=96G;  tt=48:00:00; sg=4; ns=16000; s2=8000; it=3000 ;;
        16) c=128; m=200G; tt=96:00:00; sg=5; ns=8000;  s2=2000; it=2400 ;;
        *)  c=64;  m=64G;  tt=48:00:00; sg=3; ns=8000;  s2=8000; it=3000 ;;
    esac
    CPU_L="${TRAIN_CPUS:-$c}"; MEM_L="${TRAIN_MEM:-$m}"; TT="${TRAIN_TIME:-$tt}"; SEG="${SEGMENTS:-$sg}"
    NS_L="${NS:-$ns}"; S2_L="${S2SUB:-$s2}"; IT_L="${ITERS:-$it}"
    read -r E REFNAME <<< "$(eref "$L")"
    D="$BASE_DIR/square_${L}x${L}/c${A}l${LAM}_${TAG}"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
    STEM="$D/rbm_square_${L}x${L}_proj_a${A}_l${LAM}"
    ivar="INIT_SYM_$L"; INIT="${!ivar:-}"
    if [ -n "$INIT" ]; then
        [ -f "$INIT" ] || { echo "$ivar=$INIT not found"; exit 1; }
        [ "$DRY_RUN_SUBMIT" = 1 ] || cp "$INIT" "$D/init.sym"; INIT="$D/init.sym"
    fi
    lat="LATTICE=square LX=$L LY=$L COMPLEX=1 ALPHA=$A"
    pre="export PATH=\$HOME/.juliaup/bin:\$PATH OPENBLAS_NUM_THREADS=$CPU_L OMP_NUM_THREADS=1; cd $D"
    train="$pre; $lat E_REF=$E S2_LAMBDA=$LAM S2_SUBSET=$S2_L N_SAMPLES=$NS_L ITERS=$IT_L ELOC_CLIP=$CLIP RESUME=1 OUT=$STEM"
    train+="${INIT:+ INIT_SYM=$INIT}${ETA:+ ETA=$ETA}${DIAG_SHIFT:+ DIAG_SHIFT=$DIAG_SHIFT}"
    train+=" $JL --project=$JULIAENV -t $CPU_L $PKG/train_projected.jl"
    chk="$pre; $lat STEM=$STEM N_SAMPLES=100000 S2_SAMPLES=20000 E_REF=$E REF_NAME=$REFNAME"
    chk+=" $JL --project=$JULIAENV -t $CPU_L $PKG/check_projected.jl > $D/check.txt 2>&1;"
    chk+=" [ -f $STEM.done ] || echo 'WARNING: training not finished; checked the best parameters so far' >> $D/check.txt"
    echo; echo "---- square ${L}x${L}: projected α=$A λ=$LAM, $NS_L samples (×2 late), S² subset $S2_L, $IT_L its, ELOC_CLIP=$CLIP"
    echo "     $CPU_L CPUs, $MEM_L, $SEG × $TT; ref $E ($REFNAME)${INIT:+; warm start from $INIT}"
    dep=""; jobs=""
    for k in $(seq 1 "$SEG"); do
        j=$(submit sbatch --parsable ${dep:+--dependency=afterany:$dep} -J "sp_${L}_s$k" -A "$ACCOUNT" -p "$PART" \
                   -N1 -n1 -c"$CPU_L" --mem="$MEM_L" -t "$TT" -o "$D/logs/train_s${k}_%j.out" --wrap="$train")
        dep="$j"; jobs+=" $j"
    done
    cj=$(submit sbatch --parsable --dependency=afterany:"$dep" -J "sc_${L}" -A "$ACCOUNT" -p "$PART" -N1 -n1 \
                -c"$CPU_L" --mem="$MEM_L" -t 04:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
    echo "[train]$jobs   [check] $cj"
done
echo
echo "Progress:  grep -E '^ +[0-9]+  E/N' $BASE_DIR/square_*/c${A}l${LAM}_${TAG}/logs/train_s*.out | tail"
echo "Summary:   cat $BASE_DIR/square_*/c${A}l${LAM}_${TAG}/check.txt"
