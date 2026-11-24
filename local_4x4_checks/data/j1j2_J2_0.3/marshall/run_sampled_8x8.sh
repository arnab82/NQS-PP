#!/bin/bash
# 8x8 J1-J2 J2 = 0.3 band state (C4v alpha = 8, Marshall prior): sampled Marshall overlap and phase distribution for fig_marshall.
# Needs state_8x8/rbm_j1j2_8x8_J2_0.3_proj_a8_l4.{sym,irrep,bin} (copied from /N/slate/abachhar/PP-NQS/j1j2-projected/8x8_J20.3/c8l4/).
D=$(cd "$(dirname "$0")" && pwd); S=/Users/arnab/arnab/workspace/NQS-PP-study
export PATH="$HOME/.juliaup/bin:$PATH"
LATTICE=j1j2 LX=8 LY=8 J2=0.3 ALPHA=8 COMPLEX=1 STEM=$D/state_8x8/rbm_j1j2_8x8_J2_0.3_proj_a8_l4 N_SAMPLES=40000 \
  OUT=$D/phases/phase_8x8_c8l4_sampled.csv julia --project=$S/env -t 4 $S/local_4x4_checks/data/j1j2_J2_0.5/exactdyn/marshall_sampled.jl > $D/sampled_8x8.out 2>&1
