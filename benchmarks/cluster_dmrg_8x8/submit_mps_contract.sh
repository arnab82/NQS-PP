#!/bin/bash
# Perfect sampling of the DMRG MPS + contraction with the stored PP operator W(t) of the 8x8 square run (1e-6 + w8),
# t = 0 ... 0.30, both channels.  Two modes:
#   MODE=timing (default): 1 task, 64 samples (one per thread), GROUP_FRACTION=0.02 of the flip groups, time scaled to all
#                          groups -> cost per sample at every t.  Cheap; this is the number for the appendix.
#   MODE=full:            ARRAY tasks x NSAMPLES samples, all groups, correlators (accuracy check against PP-NQS / PP-QMC).
# Needs: mps_D<D>.jls from submit_dmrg.sh (D = MPS_D, default 2000) and the W files (W_DIR, labels below).
#   ACCOUNT=r01859 PART=general MODE=timing ./submit_mps_contract.sh        (AFTER=<dmrg job id> to chain it)
set -e
cd "$(dirname "$0")"; PKG=$(pwd)
OUT=${OUTDIR:-/N/slate/$USER/PP-NQS/benchmarks/dmrg_8x8}; mkdir -p $OUT/logs $OUT/contract
WD=${W_DIR:-/N/scratch/$USER/PP-NQS/square-projected/square_8x8/c8l4/dyn_cut1e-6_w8/W}
LX=${LABEL_X:-xtx_square_8x8_cut1e-6_w8_a8}; LZ=${LABEL_Z:-ztz_square_8x8_cut1e-6_w8_a8}
D=${MPS_D:-2000}; MODE=${MODE:-timing}
for s in 0 1 2 3 4 5 6; do
  for l in $LX $LZ; do [ -f $WD/W_${l}_t$s.bin ] || { echo "missing $WD/W_${l}_t$s.bin (set W_DIR / LABEL_X / LABEL_Z)"; exit 1; }; done
done
if [ "$MODE" = timing ]; then ARR=1; NS=${NSAMPLES:-64}; FR=${GROUP_FRACTION:-0.02}; TT=${TIME:-24:00:00}
else ARR=${ARRAY:-1-8}; NS=${NSAMPLES:-64}; FR=1; TT=${TIME:-48:00:00}; fi
dep=""; [ -n "$AFTER" ] && dep="--dependency=afterok:$AFTER"
cmd="sbatch --parsable -J mpspp8_$MODE -A ${ACCOUNT:-r01859} -p ${PART:-general} --array=$ARR -N1 -n1 -c64 --mem=${MEM:-200G} -t $TT $dep \
  -o $OUT/logs/mpspp_${MODE}_%A_%a.out --wrap='export PATH=\$HOME/.juliaup/bin:\$PATH; \
  LATTICE=square L=8 MPS_FILE=$OUT/mps_D$D.jls W_DIR=$WD LABEL_X=$LX LABEL_Z=$LZ STEPS=\"${STEPS:-0 1 2 3 4 5 6}\" \
  NSAMPLES=$NS GROUP_FRACTION=$FR SEED=\$SLURM_ARRAY_TASK_ID OUT=$OUT/contract/${MODE}_D${D}_s\$SLURM_ARRAY_TASK_ID \
  julia +1.11 -t 64 --project=$PKG/env $PKG/mps_sample_contract.jl'"
if [ "${DRY:-0}" = 1 ]; then echo "$cmd"; else id=$(eval $cmd); echo "mps contraction ($MODE): $id"; fi
