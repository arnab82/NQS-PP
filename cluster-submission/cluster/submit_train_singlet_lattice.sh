#!/bin/bash
#
# SINGLET ground states on any lattice of lattices.jl (bilayer, J1–J2 square, triangular, kagome, honeycomb J1–J2,
# Shastry–Sutherland, ...): symmetric RBM with the spin penalty ⟨H⟩ + λ⟨S²_tot⟩ and the plateau-adaptive schedule
# (train_rbm.jl), then an independent acceptance check (check_lattice_state.jl: fresh samples, E/N vs a reference,
# var/N, V-score, ⟨S²⟩; the check job FAILS if ⟨S²⟩ ≥ S2_MAX, so jobs chained afterok:<check> never start).
#
# Same recipe as the square-lattice singlets (submit_train_singlet.sh): there the α = 4 states were spin-contaminated
# (8×8 ⟨S²⟩ 0.49) and α = 8 + λ = 4 gave 6×6 E/N 0.12 % above exact with ⟨S²⟩ 0.02.
#
# SYSTEMS = space-separated entries  lattice:L[:KEY=VAL[:KEY=VAL...]]   (KEY = any train_rbm.jl / lattices.jl variable)
# default (the five-system project, non-square part):
#   bilayer:8:JPERP=1     bilayer:12:JPERP=1      square bilayer, Marshall exact, SSE QMC reference
#   j1j2:8:J2=0.2:COMPLEX=1                       frustrated, Néel side; Marshall prior + learned phase corrections
#   j1j2:8:J2=0.5:COMPLEX=1                       sign rule badly violated; QMC impossible (sign problem)
#   triangular:6:COMPLEX=1                        non-bipartite, no sign prior (A = all false): sign fully learned
# Reference E/N (Pauli units, H = Σ_b J_b (XX+YY+ZZ)) for the check: E_REF_<lattice>_<L>[_<J2>] below, or set E_REF.
#
#   export ACCOUNT=<account> PART=general         # BASE_DIR defaults to /N/slate/$USER/PP-NQS/singlet-lattice
#   DRY_RUN_SUBMIT=1 ./submit_train_singlet_lattice.sh
#   ./submit_train_singlet_lattice.sh
#   SYSTEMS="triangular:12:COMPLEX=1" TRAIN_CPUS=64 ./submit_train_singlet_lattice.sh
# Output: $BASE_DIR/<tag>/rbm_<tag>_alpha<α>[_c]_s2_sym.bin (+ .sym .meta .ckpt .log.csv), logs/, check_<tag>.txt
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$(cd "$NQS_CLUSTER_DIR/../env" && pwd)}"; export JULIAENV
BASE_DIR="${BASE_DIR:-/N/slate/$USER/PP-NQS/singlet-lattice}"
SYSTEMS="${SYSTEMS:-bilayer:8:JPERP=1 bilayer:12:JPERP=1 j1j2:8:J2=0.2:COMPLEX=1 j1j2:8:J2=0.5:COMPLEX=1 triangular:6:COMPLEX=1}"
ALPHA="${ALPHA:-8}"; S2_LAMBDA="${S2_LAMBDA:-4}"
export PLATEAU_PATIENCE="${PLATEAU_PATIENCE:-50}" PLATEAU_WINDOW="${PLATEAU_WINDOW:-20}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
# reference energies per site, Pauli units (= 4 × S·S units)
eref() {
    case "$1" in
        bilayer_8)  echo -3.1545192 ;;   # SSE QMC, J⊥ = 1 (NQS/bilayer_analysis/sse_runs), −0.7886298 × 4
        bilayer_10) echo -3.1499052 ;;   # −0.7874763 × 4
        bilayer_12) echo -3.1481056 ;;   # −0.7870264 × 4
        j1j2_6_0.5) echo -2.01524 ;;     # 36-site ED, −0.50381 × 4
        *) echo nan ;;
    esac
}
# resources: cpus mem time, by number of sites N
res() { local n=$1; if [ "$n" -le 72 ]; then echo "32 64G 48:00:00"; elif [ "$n" -le 144 ]; then echo "48 128G 72:00:00"; else echo "64 220G 96:00:00"; fi; }
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
echo "singlet training (lattices): α = $ALPHA, λ = $S2_LAMBDA, output $BASE_DIR"
for spec in $SYSTEMS; do
    IFS=: read -r -a F <<< "$spec"; LAT="${F[0]}"; L="${F[1]}"
    KV=(); COMPLEX=0; J2=""; JPERP=""
    for kv in "${F[@]:2}"; do
        KV+=("$kv"); case "$kv" in COMPLEX=*) COMPLEX="${kv#*=}" ;; J2=*) J2="${kv#*=}" ;; JPERP=*) JPERP="${kv#*=}" ;; esac
    done
    case "$LAT" in bilayer) N=$((2 * L * L)) ;; kagome) N=$((3 * L * L)) ;; honeycomb_j1j2) N=$((2 * L * L)) ;;
                   shastry_sutherland) N=$((4 * L * L)) ;; *) N=$((L * L)) ;; esac
    ctag="$([ "$COMPLEX" = 1 ] && echo _c || true)"
    tag="${LAT}_${L}x${L}${J2:+_J2${J2}}${JPERP:+_Jp${JPERP}}"
    E="${E_REF:-$(eref "${LAT}_${L}${J2:+_${J2}}")}"
    read -r CPU MEM TIME <<< "$(res "$N")"
    CPU="${TRAIN_CPUS:-$CPU}"; MEM="${TRAIN_MEM:-$MEM}"; TIME="${TRAIN_TIME:-$TIME}"
    SUB="${S2_SUBSET:-$([ "$N" -le 64 ] && echo 0 || { [ "$N" -le 144 ] && echo 500 || echo 250; })}"
    D="$BASE_DIR/$tag"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
    RBM="$D/rbm_${tag}_alpha${ALPHA}${ctag}_s2_sym.bin"
    echo; echo "---- $tag (N = $N, complex = $COMPLEX): S2_SUBSET=$SUB, $CPU cpus $MEM $TIME, E_ref = $E -> $RBM"
    j=$(export LATTICE="$LAT" LX="$L" LY="$L" "${KV[@]}" ALPHA="$ALPHA" SYMMETRIC=1 COMPLEX="$COMPLEX" \
               ITERS="${TRAIN_ITERS:-4000}" STOP_AT="${STOP_AT:-${TRAIN_ITERS:-4000}}" N_SAMPLES="${TRAIN_SAMPLES:-4000}" \
               S2_LAMBDA="$S2_LAMBDA" S2_SUBSET="$SUB" OUTDIR="$D" RBM_FILE="$RBM" RESUME=1 ETA="${ETA:-0.01}" \
               MAX_REVERTS="${MAX_REVERTS:-40}" E_REF="$E"; \
        submit sbatch --parsable -J "s2_$tag" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$CPU" --mem="$MEM" -t "$TIME" \
               --export=ALL -o "$D/logs/train_%j.out" "$NQS_CLUSTER_DIR/run_train_rbm.sh")
    S2N=$([ "$N" -le 72 ] && echo 8000 || { [ "$N" -le 144 ] && echo 2000 || echo 800; })
    chk="export PATH=\$HOME/.juliaup/bin:\$PATH; LATTICE=$LAT LX=$L LY=$L ${KV[*]} ALPHA=$ALPHA COMPLEX=$COMPLEX RBM_FILE=$RBM"
    chk+=" N_SAMPLES=20000 S2_SAMPLES=$S2N E_REF=$E OUT=$D/check_${tag}_a${ALPHA}${ctag}.txt"
    chk+=" $JL --project=$JULIAENV -t $CPU $NQS_CLUSTER_DIR/check_lattice_state.jl"
    c=$(submit sbatch --parsable --dependency=afterok:"$j" -J "s2chk_$tag" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$CPU" --mem=32G \
               -t 12:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
    echo "[train] -> $j   [check] -> $c"
done
