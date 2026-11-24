#!/bin/bash
# One PP-NQS task (Slurm array element or local run): propagate W(t) = Z_c(t) (Pauli propagation, cutoff 1e-6, weight <= 8,
# second-order Trotter, dt = 0.05) and contract it with the 8x8 ground state (state/rbm_8x8_alpha8_c_s2_sym.bin: complex RBM
# alpha = 8, translation-shared filters, Marshall sign) on NS fresh samples per time, t <= TMAX.  Task id = TASK0 + index - 1
# sets the seed and the output file name, so tasks run in parallel and simply add up.
set -u
ROOT=$(cd "$(dirname "$0")" && pwd); R=$ROOT/results/ppnqs; mkdir -p $R
NT=${SLURM_CPUS_PER_TASK:-${NT:-8}}; i=${SLURM_ARRAY_TASK_ID:-1}
export PATH="$HOME/.juliaup/bin:$PATH" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
JL="julia"; julia +1.11 --version >/dev/null 2>&1 && JL="julia +1.11"
cd $ROOT/NQS-PP
env NX=8 ALPHA=8 COMPLEX=1 RBM_FILE=$ROOT/state/rbm_8x8_alpha8_c_s2_sym.bin OBSERVABLE=${OBS:-ztz} SOURCE_SITE=1 \
    PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=8 T_MAX=${TMAX:-0.4} DT=0.05 N_SAMPLES=${NS:-4096} SAMPLE_N_CHUNKS=1000000 RESAMPLE=1 \
    MAX_TERMS=0 OUTDIR=$R RUN_LABEL=${OBS:-ztz}_8x8_cut1e-6_w8_a8 TASK_ID=$(( ${TASK0:-1} + i - 1 )) \
    $JL --project=. -t $NT scripts/cluster/pp_nqs_fused.jl
