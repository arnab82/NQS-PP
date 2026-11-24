#!/bin/bash
# 4x4 J1-J2 at J2 = 0.3 (2026-11-22, for the comparison with the 22x22 VMC of Ferrari & Becca at J2 = 0.3):
#   1. C4v-projected complex RBM alpha = 8, spin penalty lambda = 4, irrep of the exact ground state (the c8l4 recipe of J2 = 0.2)
#   2. W(t), 1e-6 + w8, both channels, t <= 0.40      3. exact Trotter dynamics and PP x exact ground state (truncation only)
#   4. PP-NQS: 8 tasks x 2000 fresh samples per time and channel (as the J2 = 0.2 / 0.5 4x4 data)
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts; E=../../env; O=cmp4_j1j2_03; mkdir -p $O nqs W
S=nqs/j4_03_a8; T=0.4; TH=${THREADS:-8}
[ -f $S.done ] || LATTICE=j1j2 LX=4 LY=4 J2=0.3 ALPHA=8 COMPLEX=1 S2_LAMBDA=4 PG_CHARS=auto ITERS=800 N_SAMPLES=2000 SEED=1 OUT=$S \
  julia -t $TH --project=$E $C/train_projected.jl > nqs/train_j4_03.log 2>&1
echo TRAINED > $O/stage
for ch in xtx ztz; do
  ls W/DONE_${ch}_j1j2_4x4_J20.3* >/dev/null 2>&1 || THREADS=$TH ./propagate.sh j1j2 4 0.3 $ch $T 8 > $O/prop_$ch.log 2>&1
done
echo PROPAGATED > $O/stage
[ -s $O/exact_j1j2.csv ] || LATTICE=j1j2 LX=4 LY=4 J2=0.3 julia -t $TH --project=$E $HOME/arnab/workspace/NQS-PP/test/test_lattice_trotter.jl 1 $T $O/exact_j1j2.csv > $O/exact.log 2>&1
[ -s $O/ppexact_j1j2.csv ] || LATTICE=j1j2 LX=4 LY=4 J2=0.3 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=8 julia -t $TH --project=$E $HOME/arnab/workspace/NQS-PP/test/test_lattice_pp_exact.jl 1 $T $O/ppexact_j1j2.csv > $O/ppexact.log 2>&1
echo EXACT > $O/stage
for k in 1 2 3 4 5 6 7 8; do for ch in xtx ztz; do
  [ -s $O/nqs_corr_${ch}_j1j2_t1_s$k.csv ] && continue
  LATTICE=j1j2 LX=4 LY=4 NX=4 J2=0.3 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$S.bin OBSERVABLE=$ch \
    W_DIR=W W_LABEL=${ch}_j1j2_4x4_J20.3 T_MAX=$T N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SAMPLE_N_CHUNKS=8 SEED=$((1000 * k + 3)) TASK_ID=$k \
    OUTDIR=$O RUN_LABEL=${ch}_j1j2 julia -t $TH --project=$E $C/cluster/pp_nqs_fused.jl > $O/ppnqs_${ch}_s$k.log 2>&1
done; done
echo DONE > $O/done
