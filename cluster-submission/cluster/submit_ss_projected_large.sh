#!/bin/bash
#
# Shastry–Sutherland (dimer coupling J = 1, nearest-neighbour J′): point-group-projected complex RBM ground states on
# L×L-site clusters (L even; LX = LY = L/2 cells of 2×2 sites), α = 4, spin penalty λ = 4, Marshall sign prior (neel),
# bond moves in the sampler (BOND_MOVES = 0.5), full p4g point group (8 operations incl. glides, found automatically),
# trivial irrep. The spin-parity projection is NOT needed: the RBM alone is flip-symmetric here.
# J′/J = 0.63 is the dimer phase: the dimer-singlet product is the exact ground state at every size, so it is written
# directly (INIT_DIMER=1 INIT_DIMER_NOISE=0, PRIOR=dimer; a 30-iteration job that only confirms E/N = −1.5) instead of
# trained. J′/J = 0.72 (plaquette) and 0.80 (Néel) are trained from a cold start.
# Laptop checks (2026-11-10): 16 sites vs exact diagonalization: +0.008 % (0.63), +0.07 % (0.72), +0.08 % (0.80);
# 36 sites: 0.80 within ≈ 0.06 % of DMRG (bond dimension 1000). Without bond moves the dimer-like states sample with
# acceptance ≈ 0.07 and stall (+1.8 % at 0.63); without the glides the projection misses half of the point group.
#
#   L    N     cells   N_SAMPLES (×2 late)   S2_SUBSET   ITERS   CPUs   segments × walltime
#   6     36   3×3      3000                  1000         800     32     1 × 12 h
#   8     64   4×4      4000                  1000        1000     64     2 × 24 h
#   10   100   5×5      6000                  1000        1200     64     2 × 48 h
#
# Reference E/N (Pauli units, 4 × S·S): 0.63 → −1.5 exactly (dimer product). 6×6: DMRG on the same torus, bond
# dimension 1500 (0.083 % above exact on the square-lattice check J = 0, J′ = 1): 0.72 −1.5971561, 0.80 −1.8018352 (upper
# bounds; the truth is ≈ 0.1 % lower). 8×8, 10×10 at 0.72 / 0.80: none (judge by var/N and ⟨S²⟩).
#
#   export ACCOUNT=<account> PART=general         # SS_BASE_DIR defaults to /N/slate/$USER/PP-NQS/ss-projected
#   DRY_RUN_SUBMIT=1 SIZES="8 10" ./submit_ss_projected_large.sh
#   SIZES="8 10" ./submit_ss_projected_large.sh
# Optional: SIZES (8 10), JPS (0.63 0.72 0.80), ALPHA, LAMBDA, ITERS, NS, S2SUB, SEGMENTS, TRAIN_TIME, TRAIN_CPUS,
# TRAIN_MEM, PG_CHARS (default irrep1; "scan" tries the four 1D irreps), BOND_MOVES (0.5), RUN_TAG (folder c4l4_<tag>),
# TRAIN_EXTRA / CHECK_EXTRA (2026-11-23: extra VAR=value settings put on the training / check command line, e.g.
# TRAIN_EXTRA="PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20" CHECK_EXTRA="NCHAINS=128 NBURN=2000"),
# TRAIN_NCHAINS (16), TRAIN_NBURN (100): one chain per thread with 30 burn-in sweeps (the trainer default) left the
# 64-CPU runs of 2026-11-11 at +2–4 % with ⟨S²⟩ 0.15–0.57; 16 chains is what the laptop runs used.
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
BASE_DIR="${SS_BASE_DIR:-/N/slate/$USER/PP-NQS/ss-projected}"
SIZES="${SIZES:-8 10}"; JPS="${JPS:-0.63 0.72 0.80}"; A="${ALPHA:-4}"; LAM="${LAMBDA:-4}"; BM="${BOND_MOVES:-0.5}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
eref() { case "$1_$2" in *_0.63) echo "-1.5 dimer_product_exact" ;; 6_0.72) echo "-1.5971561 DMRG_m1500_6x6" ;;
                         6_0.80) echo "-1.8018352 DMRG_m1500_6x6" ;; *) echo "nan none" ;; esac; }
for L in $SIZES; do
    [ $((L % 2)) -eq 0 ] || { echo "L = $L: Shastry–Sutherland clusters need even L (2×2-site cells)"; exit 1; }
    C=$((L / 2))
    case "$L" in      # defaults: CPUs  mem  segment walltime  segments  samples  S² subset  iterations
        4|6) c=32; m=16G; tt=12:00:00; sg=1; ns=3000; s2=1000; it=800 ;;
        8)   c=64; m=32G; tt=24:00:00; sg=2; ns=4000; s2=1000; it=1000 ;;
        *)   c=64; m=48G; tt=48:00:00; sg=2; ns=6000; s2=1000; it=1200 ;;
    esac
    CPU_L="${TRAIN_CPUS:-$c}"; MEM_L="${TRAIN_MEM:-$m}"; TT="${TRAIN_TIME:-$tt}"; SEG="${SEGMENTS:-$sg}"
    NS_L="${NS:-$ns}"; S2_L="${S2SUB:-$s2}"; IT_L="${ITERS:-$it}"
    for JP in $JPS; do
        read -r E REFNAME <<< "$(eref "$L" "$JP")"
        D="$BASE_DIR/ss_${L}x${L}_jp${JP}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
        STEM="$D/rbm_ss_${L}x${L}_jp${JP}_proj_a${A}_l${LAM}"
        pre="export PATH=\$HOME/.juliaup/bin:\$PATH OPENBLAS_NUM_THREADS=$CPU_L OMP_NUM_THREADS=1; cd $D"
        if [ "$JP" = 0.63 ]; then            # exact dimer product: written, not trained
            lat="LATTICE=shastry_sutherland LX=$C LY=$C J1=1 J2=$JP PRIOR=dimer COMPLEX=1 ALPHA=$A BOND_MOVES=$BM"
            train="$pre; $lat E_REF=-1.5 S2_LAMBDA=$LAM S2_SUBSET=$S2_L N_SAMPLES=$NS_L ITERS=30 ETA=0.001 VAR_SPIKE=100 INIT_DIMER=1 INIT_DIMER_NOISE=0 OUT=$STEM"
            SEGJ=1; TTJ=04:00:00
        else
            lat="LATTICE=shastry_sutherland LX=$C LY=$C J1=1 J2=$JP PRIOR=neel COMPLEX=1 ALPHA=$A BOND_MOVES=$BM"
            train="$pre; $lat ${E:+E_REF=$E} S2_LAMBDA=$LAM S2_SUBSET=$S2_L N_SAMPLES=$NS_L ITERS=$IT_L VAR_SPIKE=100 PG_CHARS=${PG_CHARS:-irrep1} TRAIN_NCHAINS=${TRAIN_NCHAINS:-16} TRAIN_NBURN=${TRAIN_NBURN:-100} ${TRAIN_EXTRA:+$TRAIN_EXTRA }RESUME=1 OUT=$STEM"
            SEGJ=$SEG; TTJ=$TT
        fi
        [ "$E" = nan ] && train="${train/E_REF=nan /}"
        train+=" $JL --project=$JULIAENV -t $CPU_L $PKG/train_projected.jl"
        chk="$pre; $lat ${CHECK_EXTRA:+$CHECK_EXTRA }STEM=$STEM N_SAMPLES=40000 S2_SAMPLES=10000 E_REF=$E REF_NAME=$REFNAME"
        chk+=" $JL --project=$JULIAENV -t $CPU_L $PKG/check_projected.jl > $D/check.txt 2>&1;"
        chk+=" [ -f $STEM.done ] || echo 'WARNING: training not finished; checked the best parameters so far' >> $D/check.txt"
        echo; echo "---- Shastry–Sutherland ${L}x${L} (${C}×${C} cells) J′/J = $JP: α=$A λ=$LAM, bond moves $BM, $NS_L samples, ref $E ($REFNAME)"
        echo "     $CPU_L CPUs, $MEM_L, $SEGJ × $TTJ  ->  $D"
        dep=""; jobs=""
        for k in $(seq 1 "$SEGJ"); do
            j=$(submit sbatch --parsable ${dep:+--dependency=afterany:$dep} -J "ssp_${L}_${JP}_s$k" -A "$ACCOUNT" -p "$PART" \
                       -N1 -n1 -c"$CPU_L" --mem="$MEM_L" -t "$TTJ" -o "$D/logs/train_s${k}_%j.out" --wrap="$train")
            dep="$j"; jobs+=" $j"
        done
        cj=$(submit sbatch --parsable --dependency=afterany:"$dep" -J "ssc_${L}_${JP}" -A "$ACCOUNT" -p "$PART" -N1 -n1 \
                    -c"$CPU_L" --mem="$MEM_L" -t 06:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
        echo "[train]$jobs   [check] $cj"
    done
done
echo
echo "Progress:  tail -3 $BASE_DIR/*/c${A}l${LAM}/rbm_*.log.csv      (iter,E,err,varE,acc,S2; E total, Pauli units; divide by N)"
echo "Summary:   grep -h 'E/N\|ΔE\|S²\|robust' $BASE_DIR/*/c${A}l${LAM}/check.txt"
