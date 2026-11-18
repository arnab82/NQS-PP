#!/bin/bash
# 4x4 J1-J2 J2=0.5 with the paper's frustrated recipe (alpha=8, lambda=4, pair product, no spin parity (same as the 6x6 paper state)), local.
cd /Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_4x4
export OPENBLAS_NUM_THREADS=8 OMP_NUM_THREADS=1
LATTICE=j1j2 LX=4 LY=4 J2=0.5 COMPLEX=1 ALPHA=8 E_REF=-2.114481 S2_LAMBDA=4 S2_SUBSET=0 N_SAMPLES=4000 ITERS=1500 ELOC_CLIP=5 PP=1 MARSHALL=0 PP_DELTA=1.0 PP_DS=0.0 PP_NOISE=0.05 RESUME=1 OUT=/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_4x4/rbm_j1j2_4x4_J2_0.5_pp_a8 julia --project=/Users/arnab/arnab/workspace/NQS-PP-study/env -t 8 /Users/arnab/arnab/workspace/NQS-PP/scripts/train_projected.jl
