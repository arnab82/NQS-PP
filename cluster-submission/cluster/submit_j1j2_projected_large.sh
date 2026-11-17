#!/bin/bash
#
# J1–J2 square lattice, large clusters: C4v-projected complex RBM, α = 8, spin penalty λ = 4 (the recipe that removed
# the spin contamination on 4×4: E/N +0.28 % vs exact Lanczos, ⟨S²⟩ = 0.007, fidelity 0.990, magnon bands within
# 0.01 J of the exact-state bands except at (π/2, 0)).
#
# Sampling follows the large-lattice rule: more samples per iteration and a large all-pairs S² subset, so the penalty
# force and ⟨S²⟩ are not noise dominated (per-sample spread of the S² estimator is 1–2 for contaminated states, so
# 8000 samples give σ(⟨S²⟩) ≈ 0.01–0.02).
#
#   L    N_SAMPLES (×2 after 60 %)   S2_SUBSET   ITERS   CPUs   est. s/iter (late)   est. total   memory needed
#   6     4000 ( 8000)               all          2000     32     ~5                   ~3 h         < 2 GB
#   8     8000 (16000)               8000         3000     64     ~7                   ~6 h         < 3 GB
#   10   12000 (24000)               8000         3000     64     ~20                  ~15 h        < 4 GB
#   12   16000 (32000)               8000         3000     64     ~60                  ~45 h        < 6 GB
# (timings scaled from single-thread measurements of the fast kernels on a loaded laptop: per sample, sampling +
#  E + ∂logψ = 0.015 / 0.018 / 0.037 / 0.063 s and all-pairs S² = 0.004 / 0.020 / 0.063 / 0.195 s at L = 6 / 8 / 10 / 12)
# Memory is small: the SR matrix is P × P (P = 8N = 1152 at 12×12) and the log-derivative matrix P × samples is
# 0.6 GB at 12×12. The --mem below is generous; MEM=220G is fine but not needed.
#
# Each training is SEGMENTS chained jobs running the same command with RESUME=1 (checkpoint every 25 iterations; a
# finished run leaves <stem>.done and later segments exit at once), then an independent check on fresh samples
# (100k samples, all-pairs S² on 20k).
#
# References, E/N in Pauli units (H = Σ_b J_b (XX+YY+ZZ) = 4 × the S·S energy):
#   6×6   J2 = 0.5  −2.015240  Schulz, Ziman & Poilblanc, J. Phys. I 6, 675 (1996): −0.50381 S·S
#   6×6   J2 = 0.2  −2.396184  Schulz, Ziman & Poilblanc (1996), 36-site A1: −0.599046 S·S
#   8×8   J2 = 0.5  −1.994200  Hu, Becca, Parola & Sorella, PRB 88, 060402 (2013), VMC + 1 Lanczos step: −0.49855 S·S
#   8×8   J2 = 0.45 −2.045324  Nomura & Imada, PRX 11, 031034 (2021), Table 1, RBM × pair product: −0.511331 S·S
#   8×8   J2 = 0.55 −1.955280  Nomura & Imada (2021), Table 1: −0.488820 S·S  (their 8×8 J2 = 0.5: −0.498886 S·S = −1.995544)
#   10×10 J2 = 0.5  −1.990516  Nomura & Imada, PRX 11, 031034 (2021): −0.497629 S·S
#                              (Roth, Szabó & MacDonald, arXiv:2211.07749: −0.497437 S·S, ⟨S²⟩ = 0.038)
#   others          none (variance and ⟨S²⟩ only)
#
#   export ACCOUNT=<account> PART=general            # J1J2_BASE_DIR (not BASE_DIR) defaults to /N/slate/$USER/PP-NQS/j1j2-projected
#   DRY_RUN_SUBMIT=1 ./submit_j1j2_projected_large.sh
#   ./submit_j1j2_projected_large.sh                  # L = 6 8 10 12, J2 = 0.5 0.2  (8 trainings)
#   SIZES="6 8" J2S=0.5 ./submit_j1j2_projected_large.sh
#   SIZES=12 TRAIN_CPUS=128 ./submit_j1j2_projected_large.sh               # override resources (e.g. if 128 CPUs are free)
# 2026-11-09: ELOC_CLIP (default 5, local-energy clipping; 0 = off), RUN_TAG=<t> (output folder c<α>l<λ>_<t>; the old run
#   is left untouched), INIT_FROM_OLD=1 (with RUN_TAG: start from the untagged run's last checkpoint .cur, else its .sym).
# PP=1: RBM × pair product (Nomura & Imada 2021; MARSHALL=0 by default, PP_DELTA/PP_DS/PP_NOISE passed through); its
#   folder gets the tag "pp" unless RUN_TAG is set. INIT_FROM=<stem>: warm start from another run's <stem>.sym (+ <stem>.pp
#   with PP=1), e.g. J2 = 0.45 -> 0.5 on the same L (use with one size and one J2). Example (8×8):
#     SIZES=8 J2S=0.45 PP=1 ./submit_j1j2_projected_large.sh
#     SIZES=8 J2S=0.5  PP=1 RUN_TAG=pp_from045 INIT_FROM=$J1J2_BASE_DIR/8x8_J20.45/c8l4_pp/rbm_j1j2_8x8_J2_0.45_proj_a8_l4 ./submit_j1j2_projected_large.sh
# Optional: ALPHA, LAMBDA, ITERS, NS, S2SUB, SEGMENTS, TRAIN_TIME, PG_CHARS (default A1; "scan" tries all 1D irreps).
# 2026-11-10: SPIN_PARITY=1 adds the spin-parity projection ψ(gσ) + ψ(−gσ) (Nomura & Imada, PRX 11, 031034 (2021)); it
# matters with PP=1 (the RBM alone is already flip-symmetric). 4×4 J2 = 0.5, RBM × pair product, 400 iterations:
# +0.68 % → +0.32 % vs exact, about 1.6× the cost per iteration. Use a new RUN_TAG (e.g. RUN_TAG=pp_sp) so it does not
# resume a run trained without it; INIT_FROM=<stem> warm-starts from such a run. The state saves <stem>.spinparity,
# which the contraction (pp_nqs_fused.jl) reads, so the dynamics scripts need no change.
# Output: $BASE_DIR/<L>x<L>_J2<J2>/c<α>l<λ>/ (rbm_*.sym/.bin/.irrep/.log.csv, logs/, check.txt). Send back the folder.
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"; export JULIAENV
[ -n "${BASE_DIR:-}" ] && [ -z "${J1J2_BASE_DIR:-}" ] && echo "note: ignoring BASE_DIR=$BASE_DIR (set J1J2_BASE_DIR to change this script's folder)" >&2
BASE_DIR="${J1J2_BASE_DIR:-/N/slate/$USER/PP-NQS/j1j2-projected}"   # own variable: a BASE_DIR exported for another system is ignored
SIZES="${SIZES:-6 8 10 12}"; J2S="${J2S:-0.5 0.2}"
A="${ALPHA:-8}"; LAM="${LAMBDA:-4}"
PPENV=""; if [ "${PP:-0}" = 1 ]; then RUN_TAG="${RUN_TAG:-pp}"
    PPENV="PP=1 MARSHALL=${MARSHALL:-0} PP_DELTA=${PP_DELTA:-1.0} PP_DS=${PP_DS:-0.0} PP_NOISE=${PP_NOISE:-0.05} "; fi
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
eref() { case "$1_$2" in 6_0.5) echo "-2.015240 Schulz-Ziman-Poilblanc_1996" ;; 6_0.2) echo "-2.396184 Schulz-Ziman-Poilblanc_1996" ;; 8_0.5) echo "-1.995544 Nomura-Imada_2021" ;;   # was Hu et al. 2013 (-1.994200) until 2026-11-16
                         8_0.45) echo "-2.045324 Nomura-Imada_2021" ;; 8_0.55) echo "-1.955280 Nomura-Imada_2021" ;;
                         10_0.5) echo "-1.990516 Nomura-Imada_2021" ;; *) echo "nan none" ;; esac; }
for L in $SIZES; do
    case "$L" in      # defaults: CPUs  mem  segment walltime  segments  samples  S² subset  iterations
        4|6) c=32;  m=16G; tt=12:00:00; sg=1; ns=4000;  s2=0;    it=2000 ;;
        8)   c=64;  m=32G; tt=24:00:00; sg=2; ns=8000;  s2=8000; it=3000 ;;
        10)  c=64;  m=32G; tt=48:00:00; sg=3; ns=12000; s2=8000; it=3000 ;;
        *)   c=64;  m=96G; tt=48:00:00; sg=4; ns=16000; s2=8000; it=3000 ;;
    esac
    CPU_L="${TRAIN_CPUS:-$c}"; MEM_L="${TRAIN_MEM:-$m}"; TT="${TRAIN_TIME:-$tt}"; SEG="${SEGMENTS:-$sg}"
    NS_L="${NS:-$ns}"; S2_L="${S2SUB:-$s2}"; IT_L="${ITERS:-$it}"
    for J2 in $J2S; do
        read -r E REFNAME <<< "$(eref "$L" "$J2")"
        D="$BASE_DIR/${L}x${L}_J2${J2}/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
        STEM="$D/rbm_j1j2_${L}x${L}_J2_${J2}_proj_a${A}_l${LAM}"
        INITARG=""
        if [ "${INIT_FROM_OLD:-0}" = 1 ] && [ -n "${RUN_TAG:-}" ]; then   # continue from the untagged run: its last checkpoint (.cur), else best (.sym)
            OLD="${D%_$RUN_TAG}/$(basename "$STEM")"
            # .cur is used only if it has the size of .sym (a full disk can truncate it)
            for x in "$OLD.cur" "$OLD.sym"; do [ -s "$x" ] && [ "$(stat -L -c %s "$x" 2>/dev/null || stat -L -f %z "$x")" = "$(stat -L -c %s "$OLD.sym" 2>/dev/null || stat -L -f %z "$OLD.sym")" ] && { [ "$DRY_RUN_SUBMIT" = 1 ] || cp "$x" "$D/init.sym"; INITARG="INIT_SYM=$D/init.sym "; echo "     init from $x"; break; }; done
        fi
        if [ -n "${INIT_FROM:-}" ]; then                                  # explicit warm start (other coupling / run)
            [ -s "$INIT_FROM.sym" ] || { echo "INIT_FROM: $INIT_FROM.sym not found" >&2; exit 1; }
            [ "$DRY_RUN_SUBMIT" = 1 ] || cp "$INIT_FROM.sym" "$D/init.sym"; INITARG="INIT_SYM=$D/init.sym "
            if [ "${PP:-0}" = 1 ] && [ -s "$INIT_FROM.pp" ]; then
                [ "$DRY_RUN_SUBMIT" = 1 ] || cp "$INIT_FROM.pp" "$D/init.pp"; INITARG+="INIT_PP=$D/init.pp "; fi
            echo "     init from $INIT_FROM"
        fi
        lat="LATTICE=j1j2 LX=$L LY=$L J2=$J2 COMPLEX=1 ALPHA=$A"
        pre="export PATH=\$HOME/.juliaup/bin:\$PATH OPENBLAS_NUM_THREADS=$CPU_L OMP_NUM_THREADS=1; cd $D"
        train="$pre; $lat E_REF=$E S2_LAMBDA=$LAM S2_SUBSET=$S2_L N_SAMPLES=$NS_L ITERS=$IT_L ${PG_CHARS:+PG_CHARS=$PG_CHARS }ELOC_CLIP=${ELOC_CLIP:-5} ${PPENV}${INITARG}${SPIN_PARITY:+SPIN_PARITY=$SPIN_PARITY }RESUME=1 OUT=$STEM"
        train+=" $JL --project=$JULIAENV -t $CPU_L $PKG/train_projected.jl"
        chk="$pre; $lat STEM=$STEM N_SAMPLES=100000 S2_SAMPLES=20000 E_REF=$E REF_NAME=$REFNAME"
        chk+=" $JL --project=$JULIAENV -t $CPU_L $PKG/check_projected.jl > $D/check.txt 2>&1;"
        chk+=" [ -f $STEM.done ] || echo 'WARNING: training not finished; checked the best parameters so far' >> $D/check.txt"
        echo; echo "---- ${L}x${L} J2=$J2: projected α=$A λ=$LAM, $NS_L samples (×2 late), S² subset $S2_L, $IT_L its,"
        echo "     $CPU_L CPUs, $MEM_L, $SEG × $TT; ref $E ($REFNAME)"
        dep=""; jobs=""
        for k in $(seq 1 "$SEG"); do
            j=$(submit sbatch --parsable ${dep:+--dependency=afterany:$dep} -J "jp_${L}_${J2}${RUN_TAG:+_$RUN_TAG}_s$k" -A "$ACCOUNT" -p "$PART" \
                       -N1 -n1 -c"$CPU_L" --mem="$MEM_L" -t "$TT" -o "$D/logs/train_s${k}_%j.out" --wrap="$train")
            dep="$j"; jobs+=" $j"
        done
        cj=$(submit sbatch --parsable --dependency=afterany:"$dep" -J "jc_${L}_${J2}${RUN_TAG:+_$RUN_TAG}" -A "$ACCOUNT" -p "$PART" -N1 -n1 \
                    -c"$CPU_L" --mem="$MEM_L" -t 04:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
        echo "[train]$jobs   [check] $cj"
    done
done
echo
echo "Progress:  tail -3 $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/rbm_*.log.csv      (iter,E,err,varE,acc,S2; E total, Pauli units)"
echo "Summary:   grep -h '^ROW\|ΔE\|S²' $BASE_DIR/*/c${A}l${LAM}${RUN_TAG:+_$RUN_TAG}/check.txt"
