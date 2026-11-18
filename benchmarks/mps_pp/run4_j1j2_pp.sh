#!/bin/bash
# 4x4 J1-J2 (J2 = 0.5) PP-NQS with the 6x6 paper recipe: C4v-projected complex RBM alpha = 8 x pair product (no spin parity),
# trained locally (local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_4x4). Same W(t) as cmp4 (1e-6 + w10, t <= 0.30, both channels);
# 8 tasks x 2000 fresh samples per time and channel, as cmp4_big for the square lattice.  Waits for the training to finish.
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts/cluster; E=../../env; O=cmp4_j1j2_pp; mkdir -p $O
S=/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_4x4/rbm_j1j2_4x4_J2_0.5_pp_a8
until [ -f $S.done ]; do sleep 20; done
for k in 1 2 3 4 5 6 7 8; do for ch in xtx ztz; do
  [ -s $O/nqs_corr_${ch}_j1j2_t1_s$k.csv ] && continue
  LATTICE=j1j2 LX=4 LY=4 NX=4 J2=0.5 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$S.bin OBSERVABLE=$ch \
    W_DIR=W10 W_LABEL=${ch}_j1j2_4x4_J20.5_w10 T_MAX=0.3 N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SEED=$((1000 * k + 7)) SAMPLE_N_CHUNKS=8 TASK_ID=$k \
    OUTDIR=$O RUN_LABEL=${ch}_j1j2 julia -t 8 --project=$E $C/pp_nqs_fused.jl > $O/ppnqs_${ch}_s$k.log 2>&1
done; done
echo DONE > $O/done
