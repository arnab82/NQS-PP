#!/bin/bash
# 6x6 Shastry-Sutherland J'/J = 0.72, target E within 0.1 % of DMRG (-1.5971561 Pauli; user 2026-11-23).
# v4 plain RBM (persistent chains) reached 0.6 % at iterations 380-565, then jumped to var/N 2.5, S2 0.33 at ~650: VAR_SPIKE=100
# let that step through. Here the spike guard is back at its default (10), with more samples and iterations:
#   A: alpha 8, 6000 samples, 1500 iterations          B: alpha 16, same
P=/Users/arnab/arnab/workspace/NQS-PP-study/cluster-submission; D=$(cd "$(dirname "$0")" && pwd)
common="PRIOR=neel COMPLEX=1 BOND_MOVES=0.5 S2_LAMBDA=8 S2_SUBSET=2000 VAR_SPIKE=10 PG_CHARS=1,1,1,1,1,1,1,1 TRAIN_NCHAINS=64 PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20 RESUME=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 LATTICE=shastry_sutherland LX=3 LY=3 J1=1 J2=0.72 E_REF=-1.5971561 N_SAMPLES=6000 ITERS=1500"
env $common ALPHA=8 OUT=$D/rbm_a8_ss_6x6_jp0.72 nohup julia --project=$P/env -t 3 $P/train_projected.jl > $D/train_a8.out 2>&1 &
env $common ALPHA=16 OUT=$D/rbm_a16_ss_6x6_jp0.72 nohup julia --project=$P/env -t 4 $P/train_projected.jl > $D/train_a16.out 2>&1 &
# Warm start (2026-11-23 19:10): RBM filters of run A at iteration ~440 (E/N -1.5841, 0.82 % above DMRG, var/N 0.09, S2 0.004) x singlet
# pair product with the Marshall prior kept (PP_SINGLET=marshall: f~(y,x) = s(x)s(y) f~(x,y)), valence-bond start (PP_BOND_AMP=1).
#   env $common ALPHA=8 PP=1 PP_SINGLET=marshall PP_INIT=dimer PP_BOND_AMP=1.0 INIT_SYM=$D/warm_from_a8_it440.sym ITERS=1000 \
#     OUT=$D/rbmpp_warm_ss_6x6_jp0.72 julia --project=$P/env -t 3 $P/train_projected.jl > $D/train_pp_warm.out
