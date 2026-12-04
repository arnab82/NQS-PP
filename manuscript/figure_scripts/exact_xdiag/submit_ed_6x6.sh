#!/bin/bash
# submit_ed_6x6.sh -- exact S(k, omega) of the 6x6 J1-J2 model by Lanczos (ed_j1j2_dsf.jl, XDiag 0.6), one Slurm job per momentum.
# Each job recomputes the ground state (S^z = 0, k = 0 block, ~2.5e8 states) and then runs Lanczos from S^z(k)|0> in the k block,
# writing <OUT>_poles.csv and <OUT>_signals.csv after the momentum is done.
#   J2S="0.2 0.3" ./submit_ed_6x6.sh                 # all 9 path momenta (Gamma has no weight) for each J2
#   J2S=0.3 KS="3,0" DRY_RUN_SUBMIT=1 ./submit_ed_6x6.sh   # one momentum, printed only (use first as a timing/memory test)
# Before the first run, on the cluster:  cd <this folder> && julia +1.11 --project=. -e 'using Pkg; Pkg.instantiate()'
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
J2S="${J2S:-0.2 0.3}"; KS="${KS:-2,1 3,0 3,1 3,2 3,3 2,2 1,1 0,1 0,2}"
CPUS="${CPUS:-64}"; MEM="${MEM:-160G}"; TIME="${TIME:-48:00:00}"; NITER="${NITER:-300}"
OUTDIR="${OUTDIR:-/N/slate/$USER/PP-NQS/ed_6x6}"; mkdir -p "$OUTDIR/logs"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
for J2 in $J2S; do
  for k in $KS; do
    tag="ed6_J${J2}_k${k/,/}"
    cmd="export PATH=\$HOME/.juliaup/bin:\$PATH; cd $HERE; L=6 J2=$J2 KONLY=$k NITER=$NITER TMAX=1.5 OUT=$OUTDIR/ed_6x6_J${J2}_k${k/,/} $JL --project=$HERE -t $CPUS $HERE/ed_j1j2_dsf.jl"
    echo "+ $tag: $cmd"
    [ "${DRY_RUN_SUBMIT:-0}" = 1 ] || sbatch --parsable -J "$tag" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$CPUS" --mem="$MEM" -t "$TIME" \
        -o "$OUTDIR/logs/${tag}_%j.out" --wrap="$cmd"
  done
done
