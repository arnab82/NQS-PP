#!/bin/bash
# 16-site Heisenberg bilayer, J_perp = J (2026-11-23, user: bilayer points in fig:accuracy). Two tilted sqrt8 x sqrt8 layers
# (LATTICE=tbilayer16, NQS-PP src/lattices.jl): C4v, no doubled bonds, momenta Gamma, X, X', M, (+-pi/2, +-pi/2), k_z = 0, pi.
# Same recipe as run4_j1j2_03.sh:
#   1. projected complex RBM alpha = 8, spin penalty lambda = 4, irrep chosen automatically
#   2. W(t), 1e-6 + w8, both channels, t <= 0.40      3. exact Trotter dynamics and PP x exact ground state (truncation only)
#   4. PP-NQS: 8 tasks x 2000 fresh samples per time and channel
cd "$(dirname "$0")"; C=$HOME/arnab/workspace/NQS-PP/scripts; X=$HOME/arnab/workspace/NQS-PP/test; E=../../env; O=cmp16_tbilayer
mkdir -p $O nqs W; S=nqs/tb16_a8; T=0.4; TH=${THREADS:-2}; LAT="LATTICE=tbilayer16 JPERP=1"
[ -f $S.done ] || env $LAT ALPHA=8 COMPLEX=1 S2_LAMBDA=4 PG_CHARS=auto ITERS=800 N_SAMPLES=2000 SEED=1 OUT=$S \
  julia -t $TH --project=$E $C/train_projected.jl > nqs/train_tb16.log 2>&1
echo TRAINED > $O/stage
for ch in xtx ztz; do
  ls W/DONE_${ch}_tbilayer16 >/dev/null 2>&1 || env $LAT OBSERVABLE=$ch SOURCE_SITE=1 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=8 T_MAX=$T W_DIR=W \
    RUN_LABEL=${ch}_tbilayer16 julia -t $TH --project=$E $C/cluster/pp_propagate_save.jl > $O/prop_$ch.log 2>&1
done
echo PROPAGATED > $O/stage
[ -s $O/exact_tbilayer16.csv ] || env $LAT julia -t $TH --project=$E $X/test_lattice_trotter.jl 1 $T $O/exact_tbilayer16.csv > $O/exact.log 2>&1
[ -s $O/ppexact_tbilayer16.csv ] || env $LAT PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=8 julia -t $TH --project=$E $X/test_lattice_pp_exact.jl 1 $T $O/ppexact_tbilayer16.csv > $O/ppexact.log 2>&1
echo EXACT > $O/stage
for k in 1 2 3 4 5 6 7 8; do for ch in xtx ztz; do
  [ -s $O/nqs_corr_${ch}_tbilayer16_t1_s$k.csv ] && continue
  env $LAT ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=$S.bin OBSERVABLE=$ch \
    W_DIR=W W_LABEL=${ch}_tbilayer16 T_MAX=$T N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 SAMPLE_N_CHUNKS=8 SEED=$((1000 * k + 7)) TASK_ID=$k \
    OUTDIR=$O RUN_LABEL=${ch}_tbilayer16 julia -t $TH --project=$E $C/cluster/pp_nqs_fused.jl > $O/ppnqs_${ch}_s$k.log 2>&1
done; done
echo DONE > $O/done
