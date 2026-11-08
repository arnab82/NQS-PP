#!/bin/bash
#
# Optional Slurm template. Uncomment/edit these on a cluster if desired, or pass
# them on the sbatch command line.
##SBATCH -J AFMXt
##SBATCH -p <partition>
##SBATCH -A <account>
##SBATCH --mail-type=ALL
##SBATCH --mail-user=<email>
##SBATCH --nodes=1
##SBATCH --ntasks=1
##SBATCH --cpus-per-task=16
##SBATCH --time=95:00:00
##SBATCH --mem=240G

set -euo pipefail

LOCAL_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
resolve_script_dir() {
    for candidate in "${AFM_CLIP_SCRIPT_DIR:-}" "$LOCAL_SCRIPT_DIR" "${SLURM_SUBMIT_DIR:-}" "$(pwd)"; do
        [ -n "$candidate" ] || continue
        if [ -f "$candidate/build_afm_xt_csv.jl" ] && [ -f "$candidate/run_afm_coeff_clip_corr.jl" ]; then
            cd "$candidate" && pwd
            return 0
        fi
    done
    return 1
}
if ! SCRIPT_DIR="$(resolve_script_dir)"; then
    echo "Could not find build_afm_xt_csv.jl and run_afm_coeff_clip_corr.jl."
    exit 1
fi

resolve_project_dir() {
    for candidate in "${JULIAENV:-}" "$SCRIPT_DIR" "$SCRIPT_DIR/../../../.." "$HOME/SPD_applications"; do
        [ -n "$candidate" ] || continue
        if [ -f "$candidate/Project.toml" ]; then
            cd "$candidate" && pwd
            return 0
        fi
    done
    return 1
}
if ! JULIAENV="$(resolve_project_dir)"; then
    echo "Could not find Julia project. Set JULIAENV=/path/to/julia/project."
    exit 1
fi
export JULIAENV

if [ -n "${SLURM_JOB_ID:-}" ]; then
    TASK_TAG="$SLURM_JOB_ID"
else
    TASK_TAG="manual_$(date +%Y%m%d_%H%M%S)"
fi
DEFAULT_PP_MPS_DIR="$SCRIPT_DIR/generated"
DEFAULT_TMPBASE="$SCRIPT_DIR/.scratch/afm_xt_csv"

cutoff_label() {
    printf "%s" "$1" | tr -d '+' | tr -c 'A-Za-z0-9_.-' '_'
}

label_token() {
    printf "%s" "$1" | tr -d '+' | tr '.' 'p' | tr -c 'A-Za-z0-9_-' '_'
}

pauli_prefix() {
    case "$(printf "%s" "$1" | tr '[:lower:]' '[:upper:]')" in
        X|X1|X1T) printf "xt_evolution" ;;
        Z|Z1|Z1T) printf "zt_evolution" ;;
        Y|Y1|Y1T) printf "yt_evolution" ;;
        *) echo "Unsupported INITIAL_PAULI=$1; use X, Y, or Z." >&2; return 1 ;;
    esac
}

export NX="${NX:-6}"
export NY="${NY:-6}"
export L="${L:-$((NX * NY))}"
export T_MAX="${T_MAX:-4.0}"
export DT="${DT:-0.04}"
export PAULI_CUTOFF="${1:-${PAULI_CUTOFF:-1e-4}}"
export WEIGHT_TRUNCATION="${2:-${WEIGHT_TRUNCATION:-0}}"
export INITIAL_PAULI="${3:-${INITIAL_PAULI:-${PAULI_OPERATOR:-X}}}"
export WEIGHT_DAMP_ALPHA="${5:-${WEIGHT_DAMP_ALPHA:-0.0}}"
if [ -n "${4:-}" ]; then
    export PAULI_TRUNCATION_MODE="$4"
elif [ -z "${PAULI_TRUNCATION_MODE:-}" ]; then
    if [ "${WEIGHT_TRUNCATION}" -gt 0 ] 2>/dev/null; then
        export PAULI_TRUNCATION_MODE="coeff_weight"
    else
        export PAULI_TRUNCATION_MODE="coeff"
    fi
fi
export SOURCE_SITE="${SOURCE_SITE:-1}"
export PERIODIC="${PERIODIC:-1}"
export MPS_SITE_ORDER="${MPS_SITE_ORDER:-snake}"
export PAULI_SITE_ORDER="${PAULI_SITE_ORDER:-$MPS_SITE_ORDER}"
export TROTTER_ORDER="${TROTTER_ORDER:-2}"
export CHECKPOINT_EVERY="${CHECKPOINT_EVERY:-5}"
export RESUME_XT="${RESUME_XT:-1}"
export PP_MPS_DIR="${PP_MPS_DIR:-$DEFAULT_PP_MPS_DIR}"
export AFM_CLIP_DATA_DIR="${AFM_CLIP_DATA_DIR:-$PP_MPS_DIR}"
export NTHREAD="${NTHREAD:-${SLURM_CPUS_PER_TASK:-4}}"

CUTOFF_TOKEN="$(cutoff_label "$PAULI_CUTOFF")"
case "$(printf "%s" "$PAULI_TRUNCATION_MODE" | tr '[:upper:]' '[:lower:]')" in
    coeff|coefficient|coeff_truncation|coefftruncation)
        DEFAULT_CUTOFF_LABEL="$CUTOFF_TOKEN"
        ;;
    coeff_weight|weight_coeff|coeff+weight|weight+coeff|weight|max_weight)
        DEFAULT_CUTOFF_LABEL="${CUTOFF_TOKEN}_w${WEIGHT_TRUNCATION}"
        ;;
    weight_damped|damped|weight-damped|weighted_damped|wd)
        DEFAULT_CUTOFF_LABEL="${CUTOFF_TOKEN}_wd$(label_token "$WEIGHT_DAMP_ALPHA")"
        ;;
    *)
        echo "Unsupported PAULI_TRUNCATION_MODE=$PAULI_TRUNCATION_MODE" >&2
        exit 1
        ;;
esac
CUTOFF_LABEL="${PAULI_CUTOFF_LABEL:-$DEFAULT_CUTOFF_LABEL}"
export PAULI_CUTOFF_LABEL="$CUTOFF_LABEL"
export PAULI_CSV_PREFIX="${PAULI_CSV_PREFIX:-$(pauli_prefix "$INITIAL_PAULI")}"
export OUT_CSV="${OUT_CSV:-$AFM_CLIP_DATA_DIR/${PAULI_CSV_PREFIX}_${NX}x${NY}_N${L}_cut${CUTOFF_LABEL}.csv}"
export COUNT_CSV="${COUNT_CSV:-$AFM_CLIP_DATA_DIR/${PAULI_CSV_PREFIX}_${NX}x${NY}_N${L}_PauliCount_cut${CUTOFF_LABEL}.csv}"
export CHECKPOINT_FILE="${CHECKPOINT_FILE:-$AFM_CLIP_DATA_DIR/${PAULI_CSV_PREFIX}_${NX}x${NY}_N${L}_cut${CUTOFF_LABEL}.checkpoint.jld2}"

export MKL_NUM_THREADS=1
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1

module reset 2>/dev/null || true
export PATH="$HOME/.juliaup/bin:$PATH"

WORKDIR="$(pwd)"
TMPBASE="${TMPBASE:-$DEFAULT_TMPBASE}"
TMPDIR="$TMPBASE/$TASK_TAG"
mkdir -p "$TMPDIR" "$AFM_CLIP_DATA_DIR"

OUTFILE="build_afm_xt_csv_${NX}x${NY}_cut${CUTOFF_LABEL}.${TASK_TAG}.out"

echo "HOST=$(hostname)"
echo "WORKDIR=$WORKDIR"
echo "SCRIPT_DIR=$SCRIPT_DIR"
echo "TMPDIR=$TMPDIR"
echo "JULIAENV=$JULIAENV"
echo "AFM_CLIP_DATA_DIR=$AFM_CLIP_DATA_DIR"
echo "OUT_CSV=$OUT_CSV"
echo "COUNT_CSV=$COUNT_CSV"
echo "CHECKPOINT_FILE=$CHECKPOINT_FILE"
echo "T_MAX=$T_MAX"
echo "DT=$DT"
echo "PAULI_CUTOFF=$PAULI_CUTOFF"
echo "PAULI_TRUNCATION_MODE=$PAULI_TRUNCATION_MODE"
echo "WEIGHT_TRUNCATION=$WEIGHT_TRUNCATION"
echo "WEIGHT_DAMP_ALPHA=$WEIGHT_DAMP_ALPHA"
echo "INITIAL_PAULI=$INITIAL_PAULI"
echo "PAULI_CSV_PREFIX=$PAULI_CSV_PREFIX"
echo "SOURCE_SITE=$SOURCE_SITE"
echo "PAULI_SITE_ORDER=$PAULI_SITE_ORDER"
echo "NTHREAD=$NTHREAD"

cp "$SCRIPT_DIR/build_afm_xt_csv.jl" "$TMPDIR/"
cp "$SCRIPT_DIR/run_afm_coeff_clip_corr.jl" "$TMPDIR/"

cd "$TMPDIR"
touch "$OUTFILE"

if julia +1.11 --version >/dev/null 2>&1; then
    JULIA_RUN=(julia +1.11)
else
    JULIA_RUN=(julia)
fi

set +e
"${JULIA_RUN[@]}" --project="$JULIAENV" -t "$NTHREAD" \
    build_afm_xt_csv.jl "$L" "$T_MAX" "$DT" "$PAULI_CUTOFF" "$SOURCE_SITE" "$WEIGHT_TRUNCATION" "$INITIAL_PAULI" "$PAULI_TRUNCATION_MODE" "$WEIGHT_DAMP_ALPHA" >& "$OUTFILE"
JULIA_STATUS=$?
set -e
echo "JULIA_EXIT_STATUS=$JULIA_STATUS" >> "$OUTFILE"
if [ "$JULIA_STATUS" -ne 0 ]; then
    echo "Julia failed with exit status $JULIA_STATUS. Last lines from $OUTFILE:"
    tail -80 "$OUTFILE" || true
fi

cp "$OUTFILE" "$WORKDIR/$OUTFILE"
SCRATCH_COPY_DIR="$WORKDIR/build_afm_xt_csv_${NX}x${NY}_cut${CUTOFF_LABEL}.${TASK_TAG}.scr"
mkdir -p "$SCRATCH_COPY_DIR"
cp -r . "$SCRATCH_COPY_DIR/"

cd "$WORKDIR"
rm -rf "$TMPDIR"
exit "$JULIA_STATUS"
