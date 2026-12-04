#!/bin/bash
# 16-site bilayer PP-NQS with the w10 operator (1e-6 + w10, t <= 0.30), user 2026-11-24 ("use w10 operator" in fig:accuracy).
# Same state (nqs/tb16_a8.bin) and seeds as run16_tbilayer.sh (SEED = 1000 k + 7); 4 tasks per channel, 2000 samples each,
# two contraction tasks at a time (2 threads each) beside the 6x6 S-S tests.
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts; E=../../env; O=cmp16_tbilayer_w10; W=W_w10
mkdir -p $O $W; S=nqs/tb16_a8; T=0.3; LAT="LATTICE=tbilayer16 JPERP=1"; TR="PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=10"
for ch in xtx ztz; do
  ls $W/DONE_${ch}_tbilayer16 >/dev/null 2>&1 || env $LAT $TR OBSERVABLE=$ch SOURCE_SITE=1 T_MAX=$T W_DIR=$W RUN_LABEL=${ch}_tbilayer16 \
    julia -t 1 --project=$E $C/cluster/pp_propagate_save.jl > $O/prop_$ch.log 2>&1 &
done; wait
echo PROPAGATED > $O/stage
run() { k=$1; ch=$2; [ -s $O/nqs_corr_${ch}_tbilayer16_t1_s$k.csv ] && return
  env $LAT ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$S.bin OBSERVABLE=$ch W_DIR=$W W_LABEL=${ch}_tbilayer16 T_MAX=$T \
    N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SAMPLE_N_CHUNKS=8 SEED=$((1000 * k + 7)) TASK_ID=$k OUTDIR=$O RUN_LABEL=${ch}_tbilayer16 \
    julia -t 2 --project=$E $C/cluster/pp_nqs_fused.jl > $O/ppnqs_${ch}_s$k.log 2>&1; }
for k in 1 2 3 4; do run $k xtx & run $k ztz & wait; done
echo DONE > $O/done
