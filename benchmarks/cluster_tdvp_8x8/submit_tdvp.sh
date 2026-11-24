#!/bin/bash
# TDVP (time-dependent VMC) of Z_c|psi0> for the 8x8 square Heisenberg model with NetKet, for the comparison with PP-NQS.
# Same NQS family as PP-NQS: translation-symmetric complex RBM projected on C4v (alpha = ALPHA), plus a non-symmetric RBM
# (ALPHA_X) for the evolving state; RK4, holomorphic QGT + DIAG_SHIFT; NSAMPLES Monte Carlo samples; C^zz_j(t) to T_MAX.
# The ground-state training time and the TDVP time per step are both recorded (RESULT line, *_steps.csv).
# Two drivers (DRIVERS, default both): tdvp = NetKet TDVP (QGT + diag shift + pinv_smooth), schmitt = TDVPSchmitt
# (signal-to-noise regularised, Schmitt & Heyl 2020).
#   ACCOUNT=r01859 PART=general ./submit_tdvp.sh            (SEEDS="1 2 3 4" for independent replicas; DRY=1 to print)
# OURS_STATE=<abs path of ours/ours_8x8.txt> (2026-11-18): start from the PP-NQS ground state (ours_rbm.py), no GS training,
#   plain Heisenberg H (the state carries the Marshall sign); outputs tagged _ours.  E.g. DT=0.05 T_MAX=0.4 SEEDS="1 2 3".
set -e
cd "$(dirname "$0")"; PKG=$(pwd)
OUT=${OUTDIR:-/N/slate/$USER/PP-NQS/benchmarks/tdvp_8x8}; mkdir -p $OUT/logs
VENV=${VENV:-$HOME/netket-env}
A=${ALPHA:-8}; AX=${ALPHA_X:-1}; DT=${DT:-0.005}; TM=${T_MAX:-0.3}; NS=${NSAMPLES:-4096}; DS=${DIAG_SHIFT:-1e-4}; IT=${GS_ITERS:-1000}
OT=""; [ -n "${OURS_STATE:-}" ] && { [ -f "$OURS_STATE" ] || { echo "missing $OURS_STATE"; exit 1; }; OT="o"; }
for drv in ${DRIVERS:-tdvp schmitt}; do for s in ${SEEDS:-1}; do
  cmd="sbatch --parsable -J ${drv}8${OT}_s$s -A ${ACCOUNT:-r01859} -p ${PART:-general} -N1 -n1 -c64 --mem=${MEM:-200G} -t ${TIME:-48:00:00} \
    -o $OUT/logs/${drv}${OT:+_ours}_a${A}_ax${AX}_dt${DT}_ns${NS}_s${s}_%j.out --wrap='cd $OUT && export OMP_NUM_THREADS=64 XLA_FLAGS=--xla_cpu_multi_thread_eigen=true \
    && OURS_STATE=${OURS_STATE:-} DRIVER=$drv $VENV/bin/python -u $PKG/tdvp_corr.py 8 0 $A $AX $DT $TM $NS $DS $IT $s'"
  if [ "${DRY:-0}" = 1 ]; then echo "$cmd"; else id=$(eval $cmd); echo "$drv seed $s: $id"; fi
done; done
echo "progress: grep -E '^GS|^t =|RESULT' $OUT/logs/*.out"
