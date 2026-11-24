#!/bin/bash
# PP side of the like-for-like 4x4 comparison with TDVP-NQS (2026-11-18): zz channel, t <= 0.30, same samples per time as the
# TDVP ensemble (4 independent tasks x 2000), Trotter step 0.05 AND 0.005 (TDVP uses RK4 at 0.005).
#   1. W(t) at dt = 0.005 (saved on the 0.05 grid) + PP x exact state, J2 = 0 (w8) and 0.5 (w10)
#   2. PP-NQS, 4 tasks x 2000 samples, same seeds for both Trotter steps (so the dt difference is not sampling noise)
# Low priority (nice 15): the 10x10 pipeline keeps the machine.
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts/cluster; E=$HOME/arnab/workspace/NQS-PP-study/env
M=$HOME/arnab/workspace/NQS-PP-study/benchmarks/mps_pp; O=cmp4_dt; mkdir -p $O Wdt005
S5=/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_4x4/rbm_j1j2_4x4_J2_0.5_pp_a8
S0=$M/nqs/sq4_a8
for case in "square 0 8" "j1j2 0.5 10"; do
  set -- $case; lat=$1; j2=$2; w=$3; lab=ztz_${lat}_4x4_J2${j2}_w${w}_dt005
  [ -f Wdt005/DONE_$lab ] || LATTICE=$lat LX=4 LY=4 J2=$j2 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=$w DT=0.005 SAVE_EVERY=10 T_MAX=0.3 \
    W_DIR=Wdt005 RUN_LABEL=$lab OUT=$O/ppexact_dt005_$lat.csv nice -n 15 julia -t 4 --project=$E pp_dt_zz.jl > $O/ppexact_dt005_$lat.log 2>&1
done
# PP-NQS: (lattice, J2, state, W dir, W label, tag)
for case in "square 0 $S0 $M/W ztz_square_4x4_J20 dt05" "square 0 $S0 Wdt005 ztz_square_4x4_J20_w8_dt005 dt005" \
            "j1j2 0.5 $S5 $M/W10 ztz_j1j2_4x4_J20.5_w10 dt05" "j1j2 0.5 $S5 Wdt005 ztz_j1j2_4x4_J20.5_w10_dt005 dt005"; do
  set -- $case; lat=$1; j2=$2; st=$3; wd=$4; wl=$5; tag=$6
  for k in 1 2 3 4; do
    [ -s $O/nqs_corr_ztz_${lat}_${tag}_t1_s$k.csv ] && continue
    LATTICE=$lat LX=4 LY=4 NX=4 J2=$j2 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$st.bin OBSERVABLE=ztz \
      W_DIR=$wd W_LABEL=$wl T_MAX=0.3 N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SEED=$((1000 * k + 7)) SAMPLE_N_CHUNKS=4 TASK_ID=$k \
      OUTDIR=$O RUN_LABEL=ztz_${lat}_${tag} nice -n 15 julia -t 4 --project=$E $C/pp_nqs_fused.jl > $O/ppnqs_${lat}_${tag}_s$k.log 2>&1
  done
done
echo DONE > $O/DONE_pp_side
