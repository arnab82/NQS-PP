#!/bin/bash
# PP-NQS on the same 8x8 state: NTASKS independent tasks x NS samples (matched to TDVP: 3 x 4096), zz channel, t <= 0.4.
# Each task propagates W(t) itself (dt = 0.05, 1e-6 + weight 8; tens of GB at t = 0.4) and then contracts.
# Run from this folder on a login node:
#   ACCOUNT=<acct> PART=<partition> ./submit_ppnqs.sh           (DRY=1 prints the sbatch line only)
# Options: NTASKS (3)  NS (4096)  TMAX (0.4)  OBS (ztz)  CPUS (64)  MEM (128G)  TIME (48:00:00)  TASK0 (1: first task id)
set -eu
ROOT=$(cd "$(dirname "$0")" && pwd); mkdir -p $ROOT/logs $ROOT/results/ppnqs
A="-A ${ACCOUNT:?set ACCOUNT} -p ${PART:-general}"; N=${NTASKS:-3}
cmd="sbatch --parsable $A -J pp8_${OBS:-ztz} -N1 -n1 -c${CPUS:-64} --mem=${MEM:-128G} -t ${TIME:-48:00:00} --array=1-$N \
  -o $ROOT/logs/ppnqs_${OBS:-ztz}_%a_%j.out --export=ALL,NS=${NS:-4096},TMAX=${TMAX:-0.4},OBS=${OBS:-ztz},TASK0=${TASK0:-1} $ROOT/ppnqs_task.sh"
if [ "${DRY:-0}" = 1 ]; then echo "$cmd"; else echo "PP-NQS: $(eval $cmd) ($N tasks x ${NS:-4096} samples)"; fi
