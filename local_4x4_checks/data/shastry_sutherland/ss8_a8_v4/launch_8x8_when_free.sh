#!/bin/bash
# 8x8 Shastry-Sutherland, J'/J = 0.72 and 0.80, local training (user 2026-11-23: "when the Mac is free tomorrow, train 8x8 S-S
# locally first"). Resumes the v4 runs stopped on 23 Nov at iteration ~76 (same recipe as Big Red retrain_ss8_a8.sh: alpha 8,
# lambda 8, p4g + bond moves 0.5, Neel prior, 64 persistent chains, 4000 samples, 1500 iterations) with the spike guard at its
# default (VAR_SPIKE=10; the 6x6 run with VAR_SPIKE=100 jumped into a contaminated state at iteration ~650).
# Waits until the Mac is free: 4x4 J2 = 0.5 tasks 9-16 (benchmarks/mps_pp/cmp4_j1j2_pp/done16) and the 16-site bilayer
# (benchmarks/mps_pp/cmp16_tbilayer/done). Then 5 threads per coupling.
P=/Users/arnab/arnab/workspace/NQS-PP-study/cluster-submission; V4=$(cd "$(dirname "$0")" && pwd); B=/Users/arnab/arnab/workspace/NQS-PP-study/benchmarks/mps_pp
until [ -f $B/cmp4_j1j2_pp/done16 ] && [ -f $B/cmp16_tbilayer/done ]; do sleep 300; done
echo "Mac free at $(date); starting 8x8 S-S training"
common="PRIOR=neel COMPLEX=1 ALPHA=8 BOND_MOVES=0.5 S2_LAMBDA=8 S2_SUBSET=2000 VAR_SPIKE=10 PG_CHARS=irrep1 TRAIN_NCHAINS=64 PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20 RESUME=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1"
for JP in 0.72 0.80; do
  env $common LATTICE=shastry_sutherland LX=4 LY=4 J1=1 J2=$JP N_SAMPLES=4000 ITERS=1500 OUT=$V4/rbm_ss_8x8_jp${JP}_proj_a8_l8 \
    nohup julia --project=$P/env -t 5 $P/train_projected.jl >> $V4/train_rbm_ss_8x8_jp${JP}_proj_a8_l8.out 2>&1 &
done
wait
