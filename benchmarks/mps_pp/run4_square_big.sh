#!/bin/bash
# 4x4 square PP-NQS with production settings and more samples, for the accuracy figure: same state (nqs/sq4_a8, C4v-projected
# complex alpha = 8), same W(t) (1e-6 + w8, both channels, t <= 0.30) as cmp4/, 8 tasks x 2000 fresh samples per time and channel.
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts/cluster; E=../../env; mkdir -p cmp4_big
for k in 1 2 3 4 5 6 7 8; do for ch in xtx ztz; do
  [ -s cmp4_big/nqs_corr_${ch}_square_t1_s$k.csv ] && continue
  LATTICE=square LX=4 LY=4 NX=4 J2=0 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=nqs/sq4_a8.bin OBSERVABLE=$ch \
    W_DIR=W W_LABEL=${ch}_square_4x4_J20 T_MAX=0.3 N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SEED=$((1000 * k + 7)) SAMPLE_N_CHUNKS=8 TASK_ID=$k \
    OUTDIR=cmp4_big RUN_LABEL=${ch}_square julia -t 8 --project=$E $C/pp_nqs_fused.jl > cmp4_big/ppnqs_${ch}_s$k.log 2>&1
done; done
echo DONE > cmp4_big/done
