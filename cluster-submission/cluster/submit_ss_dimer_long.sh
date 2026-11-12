#!/bin/bash
#
# Shastry–Sutherland J′/J = 0.63, long-time exact-dimer reference: the Pauli propagation contracted EXACTLY with the
# dimer-singlet product (the exact ground state; dimer_pp_exact.jl), no NQS, no sampling, to t_max = 2 (Pauli units)
# instead of 0.4. Why: on the exact 16-site dynamics the lowest line at X extracted from t ≤ 0.4 is 0.62 J, from t ≤ 1.0
# 0.51 J, while the true lowest triplet is 0.436 J; resolving it needs t ≈ 2. At cutoff 1e-6 / weight 8 the operator
# doubles every step (65 M strings at t = 0.4) and a 256 GB node ends near t ≈ 0.6, so looser truncations are run side by
# side; where they overlap they show how much the truncation moves C(t). Each job stops cleanly before a step that would
# exceed MAX_TERMS (from the memory) and keeps every completed step; a walltime kill also keeps them (flushed per step).
# One job per (truncation, channel): C^xx and C^zz differ by the Trotter order (≈ 3e-3 at t = 0.4), both are needed.
#
#   export ACCOUNT=<account> PART=general
#   DRY_RUN_SUBMIT=1 ./submit_ss_dimer_long.sh      # preview
#   ./submit_ss_dimer_long.sh
# Optional: L (6), TRUNCS ("1e-6:8 1e-5:8 1e-5:6 1e-4:8", cutoff:weight), T_MAX (2.0), CPUS (64), MEM (240G),
# TIME (96:00:00), CHANNELS_LIST ("x z").
# Output: $SS_BASE_DIR/ss_<L>x<L>_jp0.63/long_t<T_MAX>/cut<c>_w<w>/dimer_exact_..._{x,z}.csv (+ logs/).
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PKG="$(cd "$NQS_CLUSTER_DIR/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$PKG/env}"
BASE_DIR="${SS_BASE_DIR:-/N/slate/$USER/PP-NQS/ss-projected}"
L="${L:-6}"; JP=0.63; TMAX="${T_MAX:-2.0}"; TRUNCS="${TRUNCS:-1e-6:8 1e-5:8 1e-5:6 1e-4:8}"
CPU="${CPUS:-64}"; MEM="${MEM:-240G}"; TT="${TIME:-96:00:00}"; CHS="${CHANNELS_LIST:-x z}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
[ -f "$NQS_CLUSTER_DIR/dimer_pp_exact.jl" ] || { echo "dimer_pp_exact.jl not found next to this script"; exit 1; }
grep -q MAX_TERMS "$NQS_CLUSTER_DIR/dimer_pp_exact.jl" || { echo "dimer_pp_exact.jl is the old version (no MAX_TERMS): copy the new one"; exit 1; }
N=$((L * L)); C=$((L / 2))
# ≈ 185 bytes per string per channel at 36 sites (65 M strings = 11.9 GB at t = 0.4); keep 40 % headroom
MAXT=$(( ${MEM%G} * 1000000000 / 185 * 6 / 10 ))
LATENV="LATTICE=shastry_sutherland LX=$C LY=$C J1=1 J2=$JP PRIOR=dimer"
echo "Shastry–Sutherland ${L}x${L} J′/J = $JP exact dimer, t ≤ $TMAX, truncations: $TRUNCS; $CPU CPUs $MEM $TT, MAX_TERMS $MAXT"
for tw in $TRUNCS; do
    IFS=: read -r CUT W <<< "$tw"
    D="$BASE_DIR/ss_${L}x${L}_jp${JP}/long_t${TMAX}/cut${CUT}_w${W}"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
    for ch in $CHS; do
        out="$D/dimer_exact_ss_${L}x${L}_jp${JP}_cut${CUT}_w${W}_t${TMAX}_${ch}.csv"
        if [ -f "$out" ] && [ "$(tail -n 1 "$out" | cut -d, -f1)" = "$(printf '%.6f' "$TMAX")" ]; then echo "[$tw $ch] done: $out"; continue; fi
        j=$(submit sbatch --parsable -J "sdl_${L}_${CUT}_w${W}_${ch}" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$CPU" --mem="$MEM" -t "$TT" \
                -o "$D/logs/dimer_${ch}_%j.out" \
                --wrap="export PATH=\$HOME/.juliaup/bin:\$PATH OMP_NUM_THREADS=1; export $LATENV PAULI_CUTOFF=$CUT WEIGHT_TRUNCATION=$W DT=0.05 CHANNELS=$ch MAX_TERMS=$MAXT; $JL --project=$JULIAENV -t $CPU $NQS_CLUSTER_DIR/dimer_pp_exact.jl 1 $TMAX $out")
        echo "[$tw $ch] -> $j   ($out)"
    done
done
echo; echo "Progress: tail -n 2 $BASE_DIR/ss_${L}x${L}_jp${JP}/long_t${TMAX}/*/logs/dimer_*.out"
