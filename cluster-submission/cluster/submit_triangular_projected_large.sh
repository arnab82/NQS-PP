#!/bin/bash
#
# Triangular Heisenberg (J = 1), singlet ground states on L×L clusters with L even and divisible by 3 (K and M points both
# on the k-grid: L = 6, 12): C6v-projected complex RBM, α = 8, spin penalty λ = 4, cold start.
# 2026-11-09: PRIOR=120 (default) puts the 120° three-sublattice phase (Huse & Elser 1988) into fixed visible biases,
# a_q = −i φ_q/2, φ_q = (2π/3)((i − j) mod 3); the RBM learns corrections on top (needs L divisible by 3). Without it the
# 6×6 state stalled at +10.1 % vs the 36-site exact energy. PRIOR=none restores the old ansatz. ELOC_CLIP (default 5).
# Output folder c<α>l<λ>_<RUN_TAG>, RUN_TAG default p120 (none: the old folder).
# 4×4 laptop test (vs exact diagonalization −2.1388787): projected complex α = 4 → +0.10 %, fidelity 0.9984,
# ⟨S²⟩ 0.004, bands within 0.013 J of the exact-state bands (NQS/data/triangular_s2/4x4/README.md).
# Intended for Quartz.
#
#   L    N     N_SAMPLES (×2 late)   S2_SUBSET   ITERS   CPUs   segments   est. total (64 CPUs)
#   6     36    8000 (16000)          8000         2000     32     1 × 24 h   ~4 h
#   12   144   16000 (32000)          8000         3000     64     3 × 96 h   ~75 h
# (J1–J2 kernel timings × 1.5 for |G| = 12; memory < 10 GB.)
#
# Reference, E/N in Pauli units (4 × S·S): 6×6 −2.2414936 = 4 × (−0.5603734), the exact 36-site energy quoted in
# Roth, Szabó & MacDonald, PRB 108, 054410 (2023), Table III (−0.5604 in Capriotti et al. 1999); the standard
# C6v 36-site torus — confirm against the cluster of Bernu et al. 1994 before quoting ΔE. 12×12: none.
#
#   export ACCOUNT=<account> PART=general            # TRIANGULAR_BASE_DIR (not BASE_DIR) defaults to /N/slate/$USER/PP-NQS/triangular-projected
#   DRY_RUN_SUBMIT=1 ./submit_triangular_projected_large.sh
#   ./submit_triangular_projected_large.sh
# Optional: SIZES (6 12), ALPHA, LAMBDA, ITERS, NS, S2SUB, SEGMENTS, TRAIN_TIME, TRAIN_CPUS, TRAIN_MEM.
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
case "${BASE_DIR:-}" in *triangular*) : "${TRIANGULAR_BASE_DIR:=$BASE_DIR}" ;; esac
BASE_DIR="${TRIANGULAR_BASE_DIR:-/N/slate/$USER/PP-NQS/triangular-projected}"   # own variable: a BASE_DIR exported for another system is ignored
SIZES="${SIZES:-6 12}"; A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"; PRIOR="${PRIOR:-120}"
RUN_TAG="${RUN_TAG-$([ "$PRIOR" = none ] || echo "p$PRIOR")}"; export RUN_TAG
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
eref() { case "$1" in 4) echo "-2.1388787 exact_Lanczos" ;; 6) echo "${E_REF6:--2.2414936} 36-site_ED_Roth-Szabo-MacDonald_2023" ;; *) echo "nan none" ;; esac; }
for L in $SIZES; do
    [ $((L % 6)) -eq 0 ] || [ "$L" = 4 ] || echo "WARNING: L = $L is not a multiple of 6 (K or M missing from the k-grid)"
    case "$L" in      # defaults: CPUs  mem  segment walltime  segments  samples  S² subset  iterations
        4)  c=16; m=16G; tt=12:00:00; sg=1; ns=2000;  s2=0;    it=600 ;;
        6)  c=32; m=32G; tt=24:00:00; sg=1; ns=8000;  s2=8000; it=2000 ;;
        *)  c=64; m=96G; tt=96:00:00; sg=3; ns=16000; s2=8000; it=3000 ;;
    esac
    CPU_L="${TRAIN_CPUS:-$c}"; MEM_L="${TRAIN_MEM:-$m}"; TT="${TRAIN_TIME:-$tt}"; SEG="${SEGMENTS:-$sg}"
    NS_L="${NS:-$ns}"; S2_L="${S2SUB:-$s2}"; IT_L="${ITERS:-$it}"
    read -r E REFNAME <<< "$(eref "$L")"
    [ "$PRIOR" = none ] || [ $((L % 3)) -eq 0 ] || { echo "PRIOR=$PRIOR needs L divisible by 3 (L = $L)"; exit 1; }
    D="$BASE_DIR/triangular_${L}x${L}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
    STEM="$D/rbm_triangular_${L}x${L}_proj_a${A}_l${LAM}"
    lat="LATTICE=triangular LX=$L LY=$L COMPLEX=1 ALPHA=$A PRIOR=$PRIOR"
    pre="export PATH=\$HOME/.juliaup/bin:\$PATH OPENBLAS_NUM_THREADS=$CPU_L OMP_NUM_THREADS=1; cd $D"
    train="$pre; $lat E_REF=$E S2_LAMBDA=$LAM S2_SUBSET=$S2_L N_SAMPLES=$NS_L ITERS=$IT_L ELOC_CLIP=${ELOC_CLIP:-5} RESUME=1 OUT=$STEM"
    train+=" $JL --project=$JULIAENV -t $CPU_L $PKG/train_projected.jl"
    chk="$pre; $lat STEM=$STEM N_SAMPLES=100000 S2_SAMPLES=20000 E_REF=$E REF_NAME=$REFNAME"
    chk+=" $JL --project=$JULIAENV -t $CPU_L $PKG/check_projected.jl > $D/check.txt 2>&1;"
    chk+=" [ -f $STEM.done ] || echo 'WARNING: training not finished; checked the best parameters so far' >> $D/check.txt"
    echo; echo "---- triangular ${L}x${L}: projected α=$A λ=$LAM complex, prior $PRIOR, $NS_L samples (×2 late), S² subset $S2_L, $IT_L its,"
    echo "     $CPU_L CPUs, $MEM_L, $SEG × $TT; ref $E ($REFNAME)"
    dep=""; jobs=""
    for k in $(seq 1 "$SEG"); do
        j=$(submit sbatch --parsable ${dep:+--dependency=afterany:$dep} -J "tp_${L}_s$k" -A "$ACCOUNT" -p "$PART" \
                   -N1 -n1 -c"$CPU_L" --mem="$MEM_L" -t "$TT" -o "$D/logs/train_s${k}_%j.out" --wrap="$train")
        dep="$j"; jobs+=" $j"
    done
    cj=$(submit sbatch --parsable --dependency=afterany:"$dep" -J "tc_${L}" -A "$ACCOUNT" -p "$PART" -N1 -n1 \
                -c"$CPU_L" --mem="$MEM_L" -t 06:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
    echo "[train]$jobs   [check] $cj"
done
echo
echo "Progress:  tail -3 $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/rbm_*.log.csv      (iter,E,err,varE,acc,S2; E total, Pauli units)"
echo "Summary:   grep -h '^ROW\|ΔE\|S²\|robust' $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/check.txt"
