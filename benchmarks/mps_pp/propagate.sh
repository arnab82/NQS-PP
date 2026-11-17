#!/bin/bash
# propagate.sh LATTICE L J2 CHANNEL T_MAX [WCAP] -- W(t) for the MPS-sampling benchmark (same code and truncation as production)
lat=$1; L=$2; J2=$3; ch=$4; T=$5; W=${6:-8}
cd "$(dirname "$0")"
LATTICE=$lat LX=$L LY=$L J2=$J2 OBSERVABLE=$ch SOURCE_SITE=1 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=$W T_MAX=$T W_DIR=W \
  RUN_LABEL=${ch}_${lat}_${L}x${L}_J2${J2} julia -t ${THREADS:-4} --project=../../env /Users/arnab/arnab/workspace/NQS-PP/scripts/cluster/pp_propagate_save.jl
