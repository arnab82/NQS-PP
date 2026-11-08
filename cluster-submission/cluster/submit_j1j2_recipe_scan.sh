#!/bin/bash
#
# J1–J2 square lattice: which recipe removes the spin contamination? A small scan on 4×4 and 6×6 (references below),
# so the winning settings can be scaled to 10×10 and 12×12.
#
# Why: every existing J1–J2 state (complex α = 4, Marshall prior, no penalty) is spin-contaminated, and it gets worse
# with size at J2 = 0.5: ⟨S²⟩ = 0.49 (6×6), 0.82 (8×8), 1.55 (10×10), with E/N +1.4–1.6 % above the references.
# Shallow NQS are known to sit at ⟨S²⟩ ≈ 0.6 at 10×10 (Roth, Szabó & MacDonald, arXiv:2211.07749, who reach 0.038 with a
# deep GCNN).
#
# Configs (each one train job, then an independent check job on fresh samples):
#   p8l0    plain complex RBM, α = 8,  λ = 0         control: does α alone help?
#   p8l4    plain complex RBM, α = 8,  λ = 4         the square-lattice singlet recipe
#   p8l8    plain complex RBM, α = 8,  λ = 8         stronger penalty
#   p16l4   plain complex RBM, α = 16, λ = 4         more expressive
#   c4l4    C4v-projected complex RBM, α = 4, λ = 4  point-group projection (A1) + penalty
#   c8l4    C4v-projected complex RBM, α = 8, λ = 4
#   c8l0    C4v-projected complex RBM, α = 8, λ = 0  does projection alone remove S²?
# Plain runs use the plateau-adaptive schedule (train_rbm.jl). The projected runs use train_projected.jl's
# 30/40/30 % η schedule; for N ≤ 20 they print the fidelity against Lanczos.
#
# References, E/N in Pauli units (H = Σ_b J_b (XX+YY+ZZ) = 4 × the S·S energy):
#   4×4  J2 = 0.2  −2.479496   exact Lanczos (computed here, lattices.jl exact_ground_state)
#   4×4  J2 = 0.5  −2.114481   exact Lanczos (computed here)
#   6×6  J2 = 0.5  −2.015240   Schulz, Ziman & Poilblanc, J. Phys. I 6, 675 (1996), −0.50381 S·S
#   6×6  J2 = 0.2  —           (no reference: variance and ⟨S²⟩ only)
#
#   export ACCOUNT=<account> PART=general           # BASE_DIR defaults to /N/slate/$USER/PP-NQS/j1j2-recipe
#   DRY_RUN_SUBMIT=1 ./submit_j1j2_recipe_scan.sh
#   ./submit_j1j2_recipe_scan.sh                     # all: L = 4 6, J2 = 0.5 0.2, 7 configs = 28 trainings
#   SIZES=6 J2S=0.5 CONFIGS="p8l4 c8l4" ./submit_j1j2_recipe_scan.sh
# Output: $BASE_DIR/<L>x<L>_J2<J2>/<config>/ (RBM, logs, check_<config>.txt). Send back the whole folder.
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
BASE_DIR="${BASE_DIR:-/N/slate/$USER/PP-NQS/j1j2-recipe}"
SIZES="${SIZES:-4 6}"; J2S="${J2S:-0.5 0.2}"; CONFIGS="${CONFIGS:-p8l0 p8l4 p8l8 p16l4 c4l4 c8l4 c8l0}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
eref() { case "$1_$2" in 4_0.2) echo -2.479496 ;; 4_0.5) echo -2.114481 ;; 6_0.5) echo -2.015240 ;; *) echo nan ;; esac; }
for L in $SIZES; do
    if [ "$L" -le 4 ]; then CPU=16; MEM=16G; TT=24:00:00; NS=2000; PIT=1500; CIT=800
    else                    CPU=32; MEM=64G; TT=72:00:00; NS=4000; PIT=3000; CIT=1500; fi
    for J2 in $J2S; do
        E=$(eref "$L" "$J2")
        for cfg in $CONFIGS; do
            kind=${cfg:0:1}; rest=${cfg:1}; A=${rest%%l*}; LAM=${rest#*l}
            D="$BASE_DIR/${L}x${L}_J2${J2}/$cfg"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
            lat="LATTICE=j1j2 LX=$L LY=$L J2=$J2 COMPLEX=1 ALPHA=$A S2_LAMBDA=$LAM N_SAMPLES=$NS"
            pre="export PATH=\$HOME/.juliaup/bin:\$PATH OPENBLAS_NUM_THREADS=$CPU OMP_NUM_THREADS=1; cd $D"
            echo; echo "---- ${L}x${L} J2=$J2 $cfg: $([ "$kind" = p ] && echo plain || echo C4v-projected) α=$A λ=$LAM, ref $E"
            if [ "$kind" = p ]; then
                RBM="$D/rbm_${cfg}.bin"
                train="$pre; $lat E_REF=$E SYMMETRIC=1 ITERS=$PIT PLATEAU_PATIENCE=50 PLATEAU_WINDOW=20 OUTDIR=$D RBM_FILE=$RBM RESUME=1"
                train+=" $JL --project=$JULIAENV -t $CPU $NQS_CLUSTER_DIR/train_rbm.jl"
                chk="$pre; $lat RBM_FILE=$RBM N_SAMPLES=20000 S2_SAMPLES=4000 E_REF=$E OUT=$D/check_${cfg}.txt"
                chk+=" $JL --project=$JULIAENV -t $CPU $NQS_CLUSTER_DIR/check_lattice_state.jl"
            else
                STEM="$D/rbm_${cfg}"
                train="$pre; $lat E_REF=$E ITERS=$CIT PG_CHARS=${PG_CHARS:-$([ "$L" -le 4 ] && echo auto || echo '')} OUT=$STEM"
                train+=" $JL --project=$JULIAENV -t $CPU $PKG/train_projected.jl"
                chk="$pre; $lat STEM=$STEM N_SAMPLES=20000 S2_SAMPLES=4000 $JL --project=$JULIAENV -t $CPU $PKG/check_projected.jl"
                chk+=" | tee $D/check_${cfg}.txt; echo 'ref E/N (Pauli) = $E' >> $D/check_${cfg}.txt"
            fi
            j=$(submit sbatch --parsable -J "rs_${L}_${J2}_$cfg" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$CPU" --mem="$MEM" -t "$TT" \
                       -o "$D/logs/train_%j.out" --wrap="$train")
            c=$(submit sbatch --parsable --dependency=afterany:"$j" -J "rc_${L}_${J2}_$cfg" -A "$ACCOUNT" -p "$PART" -N1 -n1 \
                       -c"$CPU" --mem=32G -t 06:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
            echo "[train] -> $j   [check] -> $c"
        done
    done
done
echo; echo "Summary when done (locally, after copying $BASE_DIR back):  python3 summarize_j1j2_scan.py <copied folder>"
