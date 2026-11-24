#!/bin/bash
# Long-chain independent check of the 6x6 Shastry-Sutherland states (2026-11-23): 128 chains x 2000 burn-in sweeps, 40000 samples,
# bond moves 0.5 (as in training), Pauli units; c4l4 = cluster states used for the 6x6 bands; g8 = local p4g runs.
P=/Users/arnab/arnab/workspace/NQS-PP-study/cluster-submission
C=/Users/arnab/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/ShastrySutherland/ss-projected
L=/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/shastry_sutherland
O=$L/ss6_longchain_check
run() {  # tag stem J' eref
  LATTICE=shastry_sutherland LX=3 LY=3 J1=1 J2=$3 PRIOR=neel COMPLEX=1 ALPHA=4 BOND_MOVES=0.5 STEM=$2 \
  NCHAINS=128 NBURN=2000 N_SAMPLES=40000 S2_SAMPLES=10000 E_REF=$4 REF_NAME=DMRG_m1500_6x6 OPENBLAS_NUM_THREADS=1 \
  julia --project=$P/env -t 5 $P/check_projected.jl > $O/check_$1.txt 2>&1
}
run c4l4_0.72 $C/ss_6x6_jp0.72/c4l4/rbm_ss_6x6_jp0.72_proj_a4_l4 0.72 -1.5971561 &
run c4l4_0.80 $C/ss_6x6_jp0.80/c4l4/rbm_ss_6x6_jp0.80_proj_a4_l4 0.80 -1.8018352 &
wait
run g8_0.72 $L/ss6_jp0.72_g8 0.72 -1.5971561 &
run g8_0.80 $L/ss6_jp0.80_g8 0.80 -1.8018352 &
wait
echo ALL_CHECKS_DONE > $O/DONE
