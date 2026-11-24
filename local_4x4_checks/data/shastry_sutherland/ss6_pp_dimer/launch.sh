#!/bin/bash
# 6x6 Shastry-Sutherland, RBM x singlet pair product (user 2026-11-23), J'/J = 0.72 and 0.80, two pair-product starts:
#   dwave : default Gutzwiller-projected d-wave start (as for J1-J2)
#   rvb   : PP_INIT=dimer with PP_BOND_AMP=1 (equal amplitude on dimer and J' bonds: resonating valence bonds)
# A pure dimer start (failed_dimer_start/) lies in the sector (1,1,1,1,-1,-1,-1,-1), not in irrep1 (all +1) where the RBM
# reaches -1.577 at 0.72, so the projection removed it (E/N -1.27, S2 4.1 at iteration 1).
# MARSHALL=0: the Marshall/Neel sign prior on top of a singlet pair product breaks S=0 on the A-B (J') bonds
# (first tries with the prior on: E/N -0.4 to +0.05, S2 20-23; failed_*_marshall/).
# Same recipe as ss8_a8_v4 otherwise (alpha 8, p4g + bond moves, Neel prior, lambda 8, 64 persistent chains, irrep1).
P=/Users/arnab/arnab/workspace/NQS-PP-study/cluster-submission; D=$(cd "$(dirname "$0")" && pwd)
common="PRIOR=neel COMPLEX=1 ALPHA=8 BOND_MOVES=0.5 S2_LAMBDA=8 S2_SUBSET=2000 VAR_SPIKE=100 PG_CHARS=1,1,1,1,1,1,1,1 TRAIN_NCHAINS=64 PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20 RESUME=1 PP=1 PP_SINGLET=1 MARSHALL=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1"
for JP in 0.72 0.80; do
  REF=$([ $JP = 0.72 ] && echo -1.5971561 || echo -1.801835)
  for S in dwave rvb; do
    extra=$([ $S = rvb ] && echo "PP_INIT=dimer PP_BOND_AMP=1.0" || echo "PP_INIT=dwave")
    env $common $extra LATTICE=shastry_sutherland LX=3 LY=3 J1=1 J2=$JP N_SAMPLES=3000 ITERS=800 E_REF=$REF OUT=$D/rbmpp_${S}_ss_6x6_jp${JP} \
      nohup julia --project=$P/env -t 2 $P/train_projected.jl > $D/train_rbmpp_${S}_ss_6x6_jp${JP}.out 2>&1 &
  done
done
# validation: pure dimer start in the dimer sector at J'/J = 0.63 must give E/N = -1.5, S2 = 0 at iteration 1
env ${common/PG_CHARS=1,1,1,1,1,1,1,1/PG_CHARS=1,1,1,1,-1,-1,-1,-1} PP_INIT=dimer PP_BOND_AMP=0 PP_NOISE=0.001 LATTICE=shastry_sutherland LX=3 LY=3 J1=1 J2=0.63 \
  N_SAMPLES=3000 ITERS=2 OUT=$D/valid_dimer_0.63 nohup julia --project=$P/env -t 1 $P/train_projected.jl > $D/valid_dimer_0.63.out 2>&1 &
