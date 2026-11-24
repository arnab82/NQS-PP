#!/bin/bash
# 4x4 J1-J2 (J2 = 0.5), alpha = 8 RBM x pair product: PP-NQS tasks 9-16 (user 2026-11-23: 16 tasks = 32 000 samples per channel for
# fig:accuracy). Same state, W(t) and settings as run4_j1j2_pp.sh; seeds 1000 k + 7 (new for k = 9..16). The two channels run in
# parallel (THREADS each). Afterwards: SYS=j1j2 MPS=none NQSDIR=cmp4_j1j2_pp ACCOUT=acc_j1j2_pp_n16 python3 accuracy_4x4.py
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts/cluster; E=../../env; O=cmp4_j1j2_pp; TH=${THREADS:-3}
S=/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_4x4/rbm_j1j2_4x4_J2_0.5_pp_a8
run_ch() {
  ch=$1
  for k in 9 10 11 12 13 14 15 16; do
    [ -s $O/nqs_corr_${ch}_j1j2_t1_s$k.csv ] && continue
    LATTICE=j1j2 LX=4 LY=4 NX=4 J2=0.5 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$S.bin OBSERVABLE=$ch \
      W_DIR=W10 W_LABEL=${ch}_j1j2_4x4_J20.5_w10 T_MAX=0.3 N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SEED=$((1000 * k + 7)) SAMPLE_N_CHUNKS=16 TASK_ID=$k \
      OUTDIR=$O RUN_LABEL=${ch}_j1j2 julia -t $TH --project=$E $C/pp_nqs_fused.jl > $O/ppnqs_${ch}_s$k.log 2>&1
  done
}
run_ch xtx & run_ch ztz & wait
echo DONE > $O/done16
