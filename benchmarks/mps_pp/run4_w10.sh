#!/bin/bash
cd "$(dirname "$0")"
for a in "square 0" "j1j2 0.5"; do for ch in ztz xtx; do set -- $a
  LATTICE=$1 LX=4 LY=4 J2=$2 OBSERVABLE=$ch SOURCE_SITE=1 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=10 T_MAX=0.3 W_DIR=W10 \
    RUN_LABEL=${ch}_${1}_4x4_J2$2_w10 julia -t 4 --project=../../env /Users/arnab/arnab/workspace/NQS-PP/scripts/cluster/pp_propagate_save.jl > W10/log_${1}_${ch}.txt 2>&1
done; done
echo ALLDONE > W10/done
