#!/bin/bash
# Item B3: bands vs state quality. Same stored W(t) (1e-6 + w8 for the square lattice, w10 for J2 = 0.5; zz channel, t <= 0.30) contracted with NQS of increasing
# alpha. 6x6 square (alpha 2, 4, 8, 16) and 4x4 J1-J2 J2 = 0.5 (alpha 2, 4, 8; exact bands as reference).
# 4 tasks per state (bootstrap over tasks), fresh samples per time.
cd "$(dirname "$0")"; R=../..; C=/Users/arnab/arnab/workspace/NQS-PP/scripts/cluster; E=$R/env; mkdir -p W states out
# operators
[ -f W/DONE_ztz_square_6x6 ] || LATTICE=square LX=6 LY=6 OBSERVABLE=ztz SOURCE_SITE=1 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=8 \
  T_MAX=0.3 W_DIR=W RUN_LABEL=ztz_square_6x6 julia -t 8 --project=$E $C/pp_propagate_save.jl > W/log_sq6.txt 2>&1
W4=$R/benchmarks/mps_pp/W10                              # 4x4 J2 = 0.5 operators, 1e-6 + w10 (frustrated models: w10)
run_case() {   # lat L J2 alpha iters wdir wlabel ns
  local lat=$1 L=$2 j2=$3 a=$4 it=$5 wd=$6 wl=$7 ns=$8; local st=states/${lat}${L}_a$a
  [ -f $st.done ] || LATTICE=$lat LX=$L LY=$L J2=$j2 ALPHA=$a COMPLEX=1 ITERS=$it N_SAMPLES=2000 SEED=1 OUT=$st \
    julia -t 8 --project=$E /Users/arnab/arnab/workspace/NQS-PP/scripts/train_projected.jl > $st.train.log 2>&1
  STEM=$st LATTICE=$lat LX=$L LY=$L J2=$j2 ALPHA=$a COMPLEX=1 N_SAMPLES=20000 S2_SAMPLES=2000 julia -t 8 --project=$E /Users/arnab/arnab/workspace/NQS-PP/scripts/check_projected.jl > $st.check.txt 2>&1
  for k in 1 2 3 4; do
    LATTICE=$lat LX=$L LY=$L NX=$L J2=$j2 ALPHA=$a COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$st.bin OBSERVABLE=ztz \
      W_DIR=$wd W_LABEL=$wl T_MAX=0.3 N_SAMPLES=$ns NCHAINS=16 RESAMPLE=1 SEED=$((100 * k)) SAMPLE_N_CHUNKS=4 TASK_ID=$k \
      OUTDIR=out RUN_LABEL=ztz_${lat}${L}_a$a julia -t 8 --project=$E $C/pp_nqs_fused.jl > out/ztz_${lat}${L}_a${a}_s$k.log 2>&1
  done
}
for a in 2 4 8; do run_case j1j2 4 0.5 $a 600 $W4 ztz_j1j2_4x4_J20.5_w10 1000; done
for a in 2 4 8 16; do run_case square 6 0 $a 600 W ztz_square_6x6 500; done
echo ALLDONE > out/done
