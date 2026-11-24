#!/bin/bash
# Quick install check before submitting (login node or an interactive session; a few minutes each, writes to smoke/):
#   ./smoke_test.sh            both;  ./smoke_test.sh tdvp | ppnqs
# TDVP: loads the ported state (must print tie_err 0.0 and max_logpsi_dev ~1e-13), one RK4 step dt = 0.005 with 256 samples.
# PP-NQS: t <= 0.10, 64 samples.
set -eu
ROOT=$(cd "$(dirname "$0")" && pwd); mkdir -p $ROOT/smoke; VENV=${VENV:-$HOME/netket-env}
what=${1:-both}
if [ $what = both ] || [ $what = tdvp ]; then
  (cd $ROOT/smoke && OURS_STATE=$ROOT/state/ours_8x8.txt DRIVER=tdvp $VENV/bin/python -u $ROOT/tdvp/tdvp_corr.py 8 0 8 1 0.005 0.005 256 1e-4 1 1 \
     2>&1 | grep -E "^GS|^driver|^t =|RESULT|Error|error" )
fi
if [ $what = both ] || [ $what = ppnqs ]; then
  (cd $ROOT && NT=${NT:-4} NS=64 TMAX=0.1 TASK0=999 bash ppnqs_task.sh 2>&1 | tail -6)
  mv $ROOT/results/ppnqs/*_s999.csv $ROOT/smoke/ 2>/dev/null || true
fi
