#!/bin/bash
cd "$(dirname "$0")"; E=../../code/env
LATTICE=square LX=4 LY=4 ALPHA=8 COMPLEX=1 STEM=../mps_pp/nqs/sq4_a8 julia -t 4 --project=$E autocorr.jl > sq4.txt 2>&1
LATTICE=j1j2 LX=4 LY=4 J2=0.5 ALPHA=8 COMPLEX=1 STEM=../mps_pp/nqs/j4_a8 julia -t 4 --project=$E autocorr.jl > j4.txt 2>&1
LATTICE=j1j2 LX=6 LY=6 J2=0.5 ALPHA=8 COMPLEX=1 STEM=../../local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_6x6/rbm_j1j2_6x6_J2_0.5_proj_a8_l4 PER_CHAIN=1000 julia -t 4 --project=$E autocorr.jl > j6.txt 2>&1
echo DONE > done
