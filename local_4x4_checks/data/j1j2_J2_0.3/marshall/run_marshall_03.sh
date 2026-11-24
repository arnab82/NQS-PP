#!/bin/bash
# 4x4 J1-J2 J2 = 0.3: sign structure vs the Marshall rule, for fig_marshall (same protocol as ../../j1j2_J2_0.2/marshall/run_marshall_02.sh).
#  c8l4:     C4v-projected complex RBM alpha = 8, lambda = 4, Marshall prior ON (symlinks to benchmarks/mps_pp/nqs/j4_03_a8, the band state)
#  c8l4_pp:  alpha = 8 x pair product, MARSHALL = 0 (does it learn the sign by itself at J2 = 0.3?)
# then exact evaluation on the full basis (s2_eval.jl, J2 = 0.3): E, fidelity, S2, Marshall overlap, phase dumps.
D=$(cd "$(dirname "$0")" && pwd); S=/Users/arnab/arnab/workspace/NQS-PP-study
export PATH="$HOME/.juliaup/bin:$PATH" OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=1
C="LATTICE=j1j2 LX=4 LY=4 J2=0.3 COMPLEX=1 ALPHA=8 S2_LAMBDA=4 S2_SUBSET=0 N_SAMPLES=4000 ITERS=1500 ELOC_CLIP=5 RESUME=1"
[ -f $D/rbm_j1j2_4x4_J2_0.3_pp_a8.done ] || env $C PP=1 MARSHALL=0 PP_DELTA=1.0 PP_DS=0.0 PP_NOISE=0.05 OUT=$D/rbm_j1j2_4x4_J2_0.3_pp_a8 \
  julia --project=$S/env -t 4 /Users/arnab/arnab/workspace/NQS-PP/scripts/train_projected.jl > $D/train_pp.out 2>&1
J2=0.3 PHASEDIR=$D/phases julia --project=$S/env -t 4 $S/local_4x4_checks/data/j1j2_J2_0.5/exactdyn/s2_eval.jl \
    $D/rbm_j1j2_4x4_J2_0.3_c8l4 8 0  $D/rbm_j1j2_4x4_J2_0.3_pp_a8 8 1 > $D/s2_eval.out 2>&1
touch $D/done
