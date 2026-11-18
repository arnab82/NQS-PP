#!/bin/bash
# Independent checks of the convergence-study states with the right flags (ALPHA, COMPLEX=1); the run_conv.sh checks omitted them.
cd "$(dirname "$0")"; R=../..
while pgrep -f "run_conv.sh|run_mps_t03b.sh" > /dev/null; do sleep 60; done
for spec in "j1j2 4 0.5 2 j1j24" "j1j2 4 0.5 4 j1j24" "j1j2 4 0.5 8 j1j24" "square 6 0 2 square6" "square 6 0 4 square6" "square 6 0 8 square6" "square 6 0 16 square6"; do
  set -- $spec; lat=$1; L=$2; j2=$3; a=$4; st=states/${5}_a$a
  [ -f $st.bin ] || continue
  STEM=$st LATTICE=$lat LX=$L LY=$L J2=$j2 ALPHA=$a COMPLEX=1 N_SAMPLES=20000 S2_SAMPLES=2000 \
    julia -t 8 --project=$R/code/env $R/code/check_projected.jl > $st.check2.txt 2>&1
done
echo DONE > recheck.done
