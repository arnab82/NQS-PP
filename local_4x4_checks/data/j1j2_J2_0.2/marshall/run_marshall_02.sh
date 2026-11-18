#!/bin/bash
# 4x4 J1-J2 J2 = 0.2: sign structure vs the Marshall rule, for fig_marshall (J2 = 0.5 counterpart: ../../j1j2_J2_0.5/exactdyn).
#  c8l4:     C4v-projected complex RBM alpha = 8, lambda = 4, Marshall prior ON (the paper's J2 = 0.2 recipe)
#  c8l4_pp:  alpha = 8 x pair product, MARSHALL = 0 (the paper's J2 >= 0.45 recipe; does it learn the Marshall sign by itself?)
# then exact evaluation on the full 2^16 basis (s2_eval.jl, J2 = 0.2): E, fidelity, S2, Marshall overlap, phase dumps.
D=$(cd "$(dirname "$0")" && pwd); S=/Users/arnab/arnab/workspace/NQS-PP-study
export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=1
C="LATTICE=j1j2 LX=4 LY=4 J2=0.2 COMPLEX=1 ALPHA=8 S2_LAMBDA=4 S2_SUBSET=0 N_SAMPLES=4000 ITERS=1500 ELOC_CLIP=5 RESUME=1"
env $C OUT=$D/rbm_j1j2_4x4_J2_0.2_c8l4 julia --project=$S/env -t 4 /Users/arnab/arnab/workspace/NQS-PP/scripts/train_projected.jl > $D/train_c8l4.out 2>&1 &
env $C PP=1 MARSHALL=0 PP_DELTA=1.0 PP_DS=0.0 PP_NOISE=0.05 OUT=$D/rbm_j1j2_4x4_J2_0.2_pp_a8 julia --project=$S/env -t 4 /Users/arnab/arnab/workspace/NQS-PP/scripts/train_projected.jl > $D/train_pp.out 2>&1 &
wait
J2=0.2 PHASEDIR=$D/phases julia --project=$S/env -t 8 $S/local_4x4_checks/data/j1j2_J2_0.5/exactdyn/s2_eval.jl \
    $D/rbm_j1j2_4x4_J2_0.2_c8l4 8 0  $D/rbm_j1j2_4x4_J2_0.2_pp_a8 8 1 > $D/s2_eval.out 2>&1
tail -5 $D/train_c8l4.out $D/train_pp.out; cat $D/s2_eval.out
