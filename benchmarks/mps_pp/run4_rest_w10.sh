#!/bin/bash
# Rest of the 4x4 comparison after the switch to w10 for the frustrated case (user, 2026-11-16):
# J2 = 0 square stays at w8; J2 = 0.5 uses 1e-6 + w10 for PP x exact state and PP-NQS.
cd "$(dirname "$0")"; C=/Users/arnab/arnab/workspace/NQS-PP/scripts/cluster; E=../../env
while kill -0 69396 2>/dev/null; do sleep 20; done          # square xtx PP-NQS (already running)
LATTICE=square LX=4 LY=4 NX=4 J2=0 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=nqs/sq4_a8.bin OBSERVABLE=ztz \
  W_DIR=W W_LABEL=ztz_square_4x4_J20 T_MAX=0.3 N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 OUTDIR=cmp4 RUN_LABEL=ztz_square \
  julia -t 4 --project=$E $C/pp_nqs_fused.jl > cmp4/ppnqs_ztz_square.log 2>&1
for ch in xtx ztz; do
  [ -f W10/DONE_${ch}_j1j2_4x4_J20.5_w10 ] || LATTICE=j1j2 LX=4 LY=4 J2=0.5 OBSERVABLE=$ch SOURCE_SITE=1 PAULI_CUTOFF=1e-6 \
    WEIGHT_TRUNCATION=10 T_MAX=0.3 W_DIR=W10 RUN_LABEL=${ch}_j1j2_4x4_J20.5_w10 julia -t 6 --project=$E $C/pp_propagate_save.jl > W10/log_j1j2_$ch.txt 2>&1
done
LATTICE=j1j2 LX=4 LY=4 J2=0.5 julia -t 4 --project=$E $C/test_lattice_trotter.jl 1 0.3 cmp4/exact_j1j2.csv > cmp4/exact_j1j2.log 2>&1
LATTICE=j1j2 LX=4 LY=4 J2=0.5 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=10 julia -t 4 --project=$E $C/test_lattice_pp_exact.jl 1 0.3 cmp4/ppexact_j1j2.csv > cmp4/ppexact_j1j2.log 2>&1
for ch in xtx ztz; do
  LATTICE=j1j2 LX=4 LY=4 NX=4 J2=0.5 ALPHA=8 COMPLEX=1 PROJECTED=1 PROJ_FAST=1 RBM_FILE=nqs/j4_a8.bin OBSERVABLE=$ch \
    W_DIR=W10 W_LABEL=${ch}_j1j2_4x4_J20.5_w10 T_MAX=0.3 N_SAMPLES=2000 NCHAINS=16 RESAMPLE=1 OUTDIR=cmp4 RUN_LABEL=${ch}_j1j2 \
    julia -t 4 --project=$E $C/pp_nqs_fused.jl > cmp4/ppnqs_${ch}_j1j2.log 2>&1
done
echo ALLDONE > cmp4/done
