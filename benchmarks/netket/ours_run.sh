#!/bin/bash
# ours_run.sh L J2 alpha iters nsamples [seed] -- the NQS-PP side: train_projected.jl with the NetKet-matched settings
# (no spin penalty, no clipping; same alpha, iterations, samples per iteration), then check_projected.jl on 20000 fresh
# samples. Prints one RESULT line (CSV). Note: train_projected doubles the samples after 60 % of the iterations.
set -euo pipefail
L=$1; J2=$2; A=$3; IT=$4; NS=$5; SEED=${6:-1}; H="$(cd "$(dirname "$0")/../.." && pwd)"
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
export LATTICE=j1j2 LX=$L LY=$L J2=$J2 ALPHA=$A COMPLEX=1
t0=$(date +%s)
ITERS=$IT N_SAMPLES=$NS S2_LAMBDA=0 ELOC_CLIP=0 SEED=$SEED OUT=$W/s julia -t 8 --project=$H/env /Users/arnab/arnab/workspace/NQS-PP/scripts/train_projected.jl > $W/train.log 2>&1
t1=$(date +%s)
STEM=$W/s N_SAMPLES=20000 S2_SAMPLES=2000 julia -t 8 --project=$H/env /Users/arnab/arnab/workspace/NQS-PP/scripts/check_projected.jl > $W/check.txt 2>&1
row=$(grep '^ROW' $W/check.txt); P=$(grep -o '[0-9]* params' $W/train.log | head -1 | cut -d' ' -f1)
E=$(echo $row | cut -d, -f5); dE=$(echo $row | cut -d, -f6); V=$(echo $row | cut -d, -f7)
echo "RESULT,ours,$L,$J2,$A,$IT,$NS,$P,$E,$dE,$V,$((t1 - t0)),$(echo "scale=3; ($t1 - $t0) / $IT" | bc)"
