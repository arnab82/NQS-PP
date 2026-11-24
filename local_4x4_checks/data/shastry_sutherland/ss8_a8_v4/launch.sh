#!/bin/bash
# v4 (2026-11-23): from-scratch training with persistent chains from iteration 1 (the recipe now in retrain_ss8_a8.sh):
# alpha 8, p4g + bond moves 0.5, Neel prior, lambda 8 on 2000 samples, 64 persistent chains (3000 sweeps from random starts, then 20
# per iteration), 4000 samples (x2 late). 8x8 at 0.72 / 0.80 (4 threads each, 1500 iterations) and a 6x6 0.72 validation run against
# DMRG (E_REF -1.5971561 Pauli, 3 threads, 800 iterations, 3000 samples).
P=/Users/arnab/arnab/workspace/NQS-PP-study/cluster-submission; V4=$(cd "$(dirname "$0")" && pwd)
common="PRIOR=neel COMPLEX=1 ALPHA=8 BOND_MOVES=0.5 S2_LAMBDA=8 S2_SUBSET=2000 VAR_SPIKE=100 PG_CHARS=irrep1 TRAIN_NCHAINS=64 PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20 RESUME=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1"
for JP in 0.72 0.80; do
  env $common LATTICE=shastry_sutherland LX=4 LY=4 J1=1 J2=$JP N_SAMPLES=4000 ITERS=1500 OUT=$V4/rbm_ss_8x8_jp${JP}_proj_a8_l8 \
    nohup julia --project=$P/env -t 4 $P/train_projected.jl > $V4/train_rbm_ss_8x8_jp${JP}_proj_a8_l8.out 2>&1 &
done
env $common LATTICE=shastry_sutherland LX=3 LY=3 J1=1 J2=0.72 N_SAMPLES=3000 ITERS=800 E_REF=-1.5971561 OUT=$V4/rbm_ss_6x6_jp0.72_proj_a8_l8 \
  nohup julia --project=$P/env -t 3 $P/train_projected.jl > $V4/train_rbm_ss_6x6_jp0.72_proj_a8_l8.out 2>&1 &
sleep 1; pgrep -fl train_projected.jl | cut -c1-60
