#!/bin/bash
# Remaining w10 contraction tasks (k = 2..4 per channel), at most 2 tasks running at a time (was 3: swapping at t = 0.30; incl. the task-1 runs
# started by run16_tbilayer_w10.sh), 3 threads each. User 2026-11-24: S-S tests stopped to finish the contraction first.
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts; E=../../env; O=cmp16_tbilayer_w10; W=W_w10; S=nqs/tb16_a8
LAT="LATTICE=tbilayer16 JPERP=1"
nrun() { pgrep -f "pp_nqs_fused.jl" | wc -l | tr -d ' '; }
for kc in "2 xtx" "3 xtx" "3 ztz" "4 xtx" "4 ztz"; do set -- $kc; k=$1; ch=$2; [ -s $O/nqs_corr_${ch}_tbilayer16_t1_s$k.csv ] && continue
  until [ "$(nrun)" -lt 2 ]; do sleep 30; done
  env $LAT ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$S.bin OBSERVABLE=$ch W_DIR=$W W_LABEL=${ch}_tbilayer16 T_MAX=0.3 \
    N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SAMPLE_N_CHUNKS=8 SEED=$((1000 * k + 7)) TASK_ID=$k OUTDIR=$O RUN_LABEL=${ch}_tbilayer16 \
    nohup julia -t 3 --project=$E $C/cluster/pp_nqs_fused.jl > $O/ppnqs_${ch}_s$k.log 2>&1 &
  sleep 60
done
until [ "$(nrun)" -eq 0 ]; do sleep 60; done
echo DONE > $O/done
