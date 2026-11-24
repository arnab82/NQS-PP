#!/bin/bash
# TDVP-NQS (NetKet) of Z_c|psi0> on the 8x8 square Heisenberg torus, starting from the PP-NQS ground state (state/ours_8x8.txt,
# no ground-state training), zz channel, t <= 0.4, NS samples, RK4.  Two drivers: tdvp (QGT + diagonal shift + pinv_smooth) and
# schmitt (signal-to-noise regularised, Schmitt & Heyl 2020).
#   production: DT = 0.005, SEEDS 1 2 3 (both drivers)        check: DT = 0.05 (the PP Trotter step), seed 1 (both drivers)
# Run from this folder on a login node:
#   ACCOUNT=<acct> PART=<partition> ./submit_tdvp.sh            (DRY=1 prints the sbatch lines only)
# Options: VENV ($HOME/netket-env)  NS (4096)  TMAX (0.4)  DIAG_SHIFT (1e-4)  CPUS (64)  MEM (200G)
#          TIME_PROD (48:00:00)  TIME_CHECK (12:00:00)  SEEDS ("1 2 3")  DRIVERS ("tdvp schmitt")  CHECK (1: also the DT = 0.05 runs)
set -eu
ROOT=$(cd "$(dirname "$0")" && pwd); OUT=$ROOT/results/tdvp; mkdir -p $OUT $ROOT/logs
A="-A ${ACCOUNT:?set ACCOUNT} -p ${PART:-general}"; VENV=${VENV:-$HOME/netket-env}; NS=${NS:-4096}; TM=${TMAX:-0.4}; DS=${DIAG_SHIFT:-1e-4}
[ -x "$VENV/bin/python" ] || { echo "no NetKet venv at $VENV: run tdvp/setup_env.sh first (VENV=... to choose the path)"; exit 1; }
sub() {   # driver seed dt time
  local cmd="sbatch --parsable $A -J td8_$1_dt$3_s$2 -N1 -n1 -c${CPUS:-64} --mem=${MEM:-200G} -t $4 -o $ROOT/logs/tdvp_$1_dt$3_s$2_%j.out \
    --wrap='cd $OUT && export OMP_NUM_THREADS=${CPUS:-64} XLA_FLAGS=--xla_cpu_multi_thread_eigen=true \
    && OURS_STATE=$ROOT/state/ours_8x8.txt DRIVER=$1 $VENV/bin/python -u $ROOT/tdvp/tdvp_corr.py 8 0 8 1 $3 $TM $NS $DS 1 $2'"
  if [ "${DRY:-0}" = 1 ]; then echo "$cmd"; else echo "$1 dt=$3 seed $2: $(eval $cmd)"; fi
}
for d in ${DRIVERS:-tdvp schmitt}; do
  for s in ${SEEDS:-1 2 3}; do sub $d $s 0.005 ${TIME_PROD:-48:00:00}; done
  [ "${CHECK:-1}" = 1 ] && sub $d 1 0.05 ${TIME_CHECK:-12:00:00}
done
echo "progress: grep -hE '^GS|^t =|RESULT' $ROOT/logs/tdvp_*.out"
