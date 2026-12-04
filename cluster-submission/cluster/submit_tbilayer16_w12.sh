#!/bin/bash
# submit_tbilayer16_w12.sh -- 16-site Heisenberg bilayer (two tilted sqrt8 x sqrt8 layers, J_perp = J), PP-NQS with a larger
# truncation than production: PAULI_CUTOFF 1e-7, WEIGHT_TRUNCATION 12, t <= 0.40 (user 2026-11-24). Checks whether the two lines
# that the production truncation (1e-6 + w8) shifts on 16 sites -- (0,0,pi) and the Goldstone-like M, k_z = pi -- come back to the
# exact values (2.773 and 0.700 J at t <= 0.30). Same RBM state (trained/tbilayer16/tb16_a8.bin, alpha 8, complex) and the same
# seeds as the local run (SEED = 1000 k + 7), 2000 samples per task and time, 8 tasks per channel.
#   STEP=submit ./submit_tbilayer16_w12.sh          # propagation (2 jobs) + contraction arrays (afterok)
#   CUT=1e-6 WMAX=10 TMAX=0.3 PROP_MEM=64G CON_MEM=64G PROP_TIME=8:00:00 CON_TIME=8:00:00 STEP=submit ./submit_tbilayer16_w12.sh
#                                                   # paper setting (user 2026-11-24): 1e-6 + w10, t <= 0.30
#   DRY=1 STEP=submit ./submit_tbilayer16_w12.sh    # print the sbatch lines only
# Output: /N/slate/$USER/PP-NQS/tbilayer16/c1e-7_w12/{results,logs}; W(t) on /N/scratch (large: up to ~1e9 strings per channel).
set -euo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PKG="$(cd "$D/.." && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"; DRY="${DRY:-0}"
JULIAENV="${JULIAENV:-$PKG/env}"
TAG="c${CUT:-1e-7}_w${WMAX:-12}_t${TMAX:-0.4}"; RUN="/N/slate/$USER/PP-NQS/tbilayer16/$TAG"; W="/N/scratch/$USER/PP-NQS/tbilayer16/$TAG/W"
RBM="$PKG/trained/tbilayer16/tb16_a8.bin"
LAT="LATTICE=tbilayer16,JPERP=1,J=1"
TRUNC="PAULI_CUTOFF=${CUT:-1e-7},WEIGHT_TRUNCATION=${WMAX:-12},T_MAX=${TMAX:-0.4},DT=0.05,MAX_TERMS=${MAX_TERMS:-5e8}"
PROP_CPUS="${PROP_CPUS:-16}"; PROP_MEM="${PROP_MEM:-128G}"; PROP_TIME="${PROP_TIME:-16:00:00}"
CON_CPUS="${CON_CPUS:-32}"; CON_MEM="${CON_MEM:-128G}"; CON_TIME="${CON_TIME:-16:00:00}"; ARRAY="${ARRAY:-1-8}"
[ "$DRY" = 1 ] || mkdir -p "$RUN/results" "$RUN/logs" "$W"
[ -f "$RBM" ] || { echo "missing $RBM"; exit 1; }
sb() { if [ "$DRY" = 1 ]; then echo "sbatch $*" >&2; echo 0; else sbatch --parsable "$@"; fi; }
[ "${STEP:-}" = submit ] || { echo "STEP=submit ./submit_tbilayer16_w12.sh   (DRY=1 to print)"; exit 0; }
for ch in xtx ztz; do
  P=$(sb -A "$ACCOUNT" -p "$PART" -J "tb16p_$ch" -N 1 -c "$PROP_CPUS" --mem="$PROP_MEM" -t "$PROP_TIME" -o "$RUN/logs/prop_${ch}_%j.out" \
      --export=ALL,$LAT,$TRUNC,OBSERVABLE=$ch,SOURCE_SITE=1,W_DIR=$W,RUN_LABEL=${ch}_tbilayer16 \
      --wrap "julia --project=$JULIAENV -t $PROP_CPUS $D/pp_propagate_save.jl")
  echo "prop $ch: $P"
  C=$(sb -A "$ACCOUNT" -p "$PART" -J "tb16c_$ch" -N 1 -c "$CON_CPUS" --mem="$CON_MEM" -t "$CON_TIME" --array="$ARRAY" \
      ${P:+--dependency=afterok:$P} -o "$RUN/logs/con_${ch}_%A_%a.out" \
      --export=ALL,$LAT,$TRUNC,ALPHA=8,COMPLEX=1,PROJECTED=1,PROJ_FAST=1,RBM_FILE=$RBM,OBSERVABLE=$ch,W_DIR=$W,W_LABEL=${ch}_tbilayer16,N_SAMPLES=2000,NCHAINS=16,RESAMPLE=1,SAMPLE_N_CHUNKS=8,OUTDIR=$RUN/results,RUN_LABEL=${ch}_tbilayer16 \
      --wrap "export TASK_ID=\$SLURM_ARRAY_TASK_ID SEED=\$((1000 * SLURM_ARRAY_TASK_ID + 7)); julia --project=$JULIAENV -t $CON_CPUS $D/pp_nqs_fused.jl")
  echo "contract $ch: $C (tasks $ARRAY)"
done
echo "results -> $RUN/results ; copy back with: tar czf ~/tb16_${TAG}_\$(date +%Y%m%d_%H%M).tgz -C /N/slate/\$USER/PP-NQS tbilayer16/$TAG/results tbilayer16/$TAG/logs"
