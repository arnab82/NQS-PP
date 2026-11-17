#!/bin/bash
# DMRG of the 8x8 square Heisenberg model, D = 200 400 800 1200 1600 2000 (6 sweeps each), resumable.
# Submits NCHAIN jobs chained with afterany: each resumes from the last finished stage; once DMRG_COMPLETE is printed the
# later jobs exit within a minute.   ACCOUNT=r01859 PART=general ./submit_dmrg.sh   (DRY=1 prints the sbatch lines)
set -e
cd "$(dirname "$0")"; PKG=$(pwd)
OUT=${OUTDIR:-/N/slate/$USER/PP-NQS/benchmarks/dmrg_8x8}; mkdir -p $OUT/logs
NCHAIN=${NCHAIN:-3}; TIME=${TIME:-48:00:00}; dep=""
for k in $(seq 1 $NCHAIN); do
  cmd="sbatch --parsable -J dmrg8 -A ${ACCOUNT:-r01859} -p ${PART:-general} -N1 -n1 -c64 --mem=${MEM:-200G} -t $TIME $dep \
    -o $OUT/logs/dmrg_%j.out --wrap='export PATH=\$HOME/.juliaup/bin:\$PATH; grep -q DMRG_COMPLETE $OUT/logs/dmrg_*.out 2>/dev/null && exit 0; \
    OUTDIR=$OUT MAXDIMS=\"${MAXDIMS:-200 400 800 1200 1600 2000}\" SWEEPS=${SWEEPS:-6} BLAS_THREADS=${BLAS_THREADS:-8} BLOCKSPARSE_THREADS=1 \
    julia +1.11 -t ${JTHREADS:-8} --project=$PKG/env $PKG/dmrg_8x8.jl'"
  if [ "${DRY:-0}" = 1 ]; then echo "$cmd"; id=DRY$k; else id=$(eval $cmd); echo "dmrg job $k: $id"; fi
  dep="--dependency=afterany:$id"
done
echo "progress: cat $OUT/dmrg_8x8.csv ; tail -f $OUT/logs/dmrg_*.out"
