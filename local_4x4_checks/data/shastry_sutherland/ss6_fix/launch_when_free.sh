#!/bin/bash
# 6x6 Shastry-Sutherland J'/J = 0.72: two fixes for the hidden spin-contaminated component (user 2026-11-23: "first fix 6x6,
# then 8x8"). The alpha 8 persistent-chain run (ss6_target01) reached 0.6 % above DMRG but drifted between clean and
# contaminated states and collapsed after iteration ~950 (var/N 41, S2 4.6 at 1290).
#   A: RBM alpha 8, 256 persistent chains (was 64), lambda 16 (was 8)
#   B: RBM alpha 8 x singlet pair product (valence-bond start, Marshall prior off) x long-range Jastrow, same chains / lambda
# Pass: E/N within ~0.5 % of DMRG (-1.5971561, Pauli) with var/N < 0.2 and S2 < 0.05 that HOLDS through iteration 1500.
# Starts when the Mac is free (4x4 J2 = 0.5 tasks 9-16 and the 16-site bilayer done); 5 threads each. 8x8 only by hand.
P=/Users/arnab/arnab/workspace/NQS-PP-study/cluster-submission; D=$(cd "$(dirname "$0")" && pwd); B=/Users/arnab/arnab/workspace/NQS-PP-study/benchmarks/mps_pp
until [ -f $B/cmp4_j1j2_pp/done16 ] && [ -f $B/cmp16_tbilayer/done ]; do sleep 300; done
echo "Mac free at $(date); starting 6x6 tests A and B"
common="COMPLEX=1 ALPHA=8 BOND_MOVES=0.5 S2_LAMBDA=16 S2_SUBSET=2000 VAR_SPIKE=10 PG_CHARS=1,1,1,1,1,1,1,1 TRAIN_NCHAINS=256 PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20 RESUME=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 LATTICE=shastry_sutherland LX=3 LY=3 J1=1 J2=0.72 E_REF=-1.5971561 N_SAMPLES=6000 ITERS=1500"
env $common PRIOR=neel OUT=$D/A_rbm_ch256_l16 nohup julia --project=$P/env -t 5 $P/train_projected.jl > $D/train_A.out 2>&1 &
env $common PRIOR=neel PP=1 PP_SINGLET=1 MARSHALL=0 PP_INIT=dimer PP_BOND_AMP=1.0 JASTROW=1 OUT=$D/B_rbm_pp_jas_ch256_l16 nohup julia --project=$P/env -t 5 $P/train_projected.jl > $D/train_B.out 2>&1 &
wait
