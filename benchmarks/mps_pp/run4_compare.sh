#!/bin/bash
# 4x4 comparison, PP side (w8, 1e-6, t <= 0.30), for J2 = 0 (square) and J2 = 0.5 (j1j2):
#   exact Trotter dynamics | PP(w8) x exact ground state (truncation only) | PP-NQS (w8, sampled NQS)
cd "$(dirname "$0")"; C=/Users/arnab/arnab/workspace/NQS-PP/scripts/cluster; E=../../env; mkdir -p cmp4
# 1. NQS for J2 = 0.5 (J2 = 0: nqs/sq4_a8 from before)
[ -f nqs/j4_a8.done ] || LATTICE=j1j2 LX=4 LY=4 J2=0.5 ALPHA=8 COMPLEX=1 ITERS=600 N_SAMPLES=2000 SEED=1 OUT=nqs/j4_a8 \
  julia -t 4 --project=$E /Users/arnab/arnab/workspace/NQS-PP/scripts/train_projected.jl > nqs/train_j4.log 2>&1
for case in "square 0 sq4_a8 square_4x4_J20" "j1j2 0.5 j4_a8 j1j2_4x4_J20.5"; do
  set -- $case; lat=$1; j2=$2; st=$3; lab=$4
  # 2. exact dynamics (untruncated Trotter on the exact ground state, same Strang order)
  LATTICE=$lat LX=4 LY=4 J2=$j2 julia -t 4 --project=$E $C/test_lattice_trotter.jl 1 0.3 cmp4/exact_$lat.csv > cmp4/exact_$lat.log 2>&1
  # 3. PP (1e-6 + w8) contracted with the exact ground state
  LATTICE=$lat LX=4 LY=4 J2=$j2 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=8 julia -t 4 --project=$E $C/test_lattice_pp_exact.jl 1 0.3 cmp4/ppexact_$lat.csv > cmp4/ppexact_$lat.log 2>&1
  # 4. PP-NQS on the stored w8 operators, 2000 fresh samples per time
  for ch in xtx ztz; do
    LATTICE=$lat LX=4 LY=4 NX=4 J2=$j2 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=nqs/$st.bin OBSERVABLE=$ch \
      W_DIR=W W_LABEL=${ch}_$lab T_MAX=0.3 N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 OUTDIR=cmp4 RUN_LABEL=${ch}_$lat \
      julia -t 4 --project=$E $C/pp_nqs_fused.jl > cmp4/ppnqs_${ch}_$lat.log 2>&1
  done
done
echo ALLDONE > cmp4/done
