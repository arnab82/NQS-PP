#!/bin/bash
# One-time: Python venv with NetKet (CPU JAX), same versions as the local validation runs.
# Big Red 200: needs Python >= 3.11 (module load python/3.11, or any python3.11 on PATH).
set -e
cd "$(dirname "$0")"
module load python/3.11 2>/dev/null || module load python 2>/dev/null || true
PY=${PYTHON:-python3.11}; command -v $PY >/dev/null || PY=python3
$PY --version
$PY -m venv ${VENV:-$HOME/netket-env}
${VENV:-$HOME/netket-env}/bin/pip install --upgrade pip
${VENV:-$HOME/netket-env}/bin/pip install -r requirements.txt
${VENV:-$HOME/netket-env}/bin/python -c "import netket, jax; print('netket', netket.__version__, 'jax', jax.__version__, jax.devices())"
