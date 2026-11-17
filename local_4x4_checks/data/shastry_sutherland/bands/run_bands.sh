#!/bin/bash
# exact dynamics (exact ground state and projected RBM), 4 sources, then the comparison. Usage: run_bands.sh <J'> <stem>
set -euo pipefail
cd "$(dirname "$0")"; jp=$1; stem=$2; B=jp$jp; mkdir -p $B
P=/Users/arnab/arnab/workspace/NQS-PP; E=../../../../env          # PauliNQS checkout (branch main) and the study env
export LATTICE=shastry_sutherland LX=2 LY=2 J1=1 J2=$jp ALPHA=4 STEM=$stem
for c in 1 2 3 4; do julia --project=$E -t 1 $P/test/test_lattice_trotter.jl $c 1.0 $B/exact_ss4_c$c.csv > $B/exact_c$c.log 2>&1 & done; wait
for c in 1 2 3 4; do julia --project=$E -t 1 $P/test/test_projected_dynamics.jl $c 1.0 $B/proj_ss4_c$c.csv > $B/proj_c$c.log 2>&1 & done; wait
JPRIME=$jp julia --project=$E compare_ss_exact.jl $B $B/compare_ss_exact.csv
