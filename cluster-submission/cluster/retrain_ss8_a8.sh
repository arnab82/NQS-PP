#!/bin/bash
#
# retrain_ss8_a8.sh (2026-11-23, v3) -- retrain the 8x8 Shastry-Sutherland ground states at J'/J = 0.72 and 0.80 FROM SCRATCH with
# persistent Markov chains, and re-contract the dynamics with them. Wraps submit_ss_projected_large.sh (training + check) and
# submit_ss_projected_dynamics.sh (propagation + contraction + post).
#
# Why v3. The v2 recipe (alpha = 8, 16 fresh chains x 100 burn-in sweeps per iteration) looked fine in training (0.72: E/N -1.5749,
# var/N 0.12, <S2> 0.06 at it 875), but 64 chains x 3000 sweeps on the same parameters gave E/N -1.440, var/N 22.8, <S2> 1.9 (0.72) and
# -1.67, var/N 17, <S2> 1.6 (0.80): most of |psi|^2 sits in a high-energy, spin-contaminated region that short chains never reach, so
# the training never learned to suppress it (the old alpha = 4 states behave the same way). Continuing from those states with
# persistent chains did not remove it within 100 iterations. v3 therefore trains from scratch with persistent chains from the first
# iteration (PERSIST_CHAINS=1: 64 chains, 3000 sweeps from random starts, then 20 per iteration; a guard that fires again on the
# parameters it just restored re-anchors instead of reverting), spin penalty lambda = 8 on 2000 samples, and checks the result with
# 128 chains x 2000 sweeps.
#
# Run from the cluster/ folder of the package:
#   STEP=train    ./retrain_ss8_a8.sh     # 2 couplings x (3 x 24 h segments, 64 CPUs, 16G) + check (ssc_8_<J'>, 128 chains x 2000 sweeps)
#   STEP=prop     ./retrain_ss8_a8.sh     # W(t) to t = 0.35 (64G); NOT needed when the c8l4_v2 propagation exists (contract links it)
#   STEP=contract ./retrain_ss8_a8.sh     # AFTER the checks pass: 80 tasks x 500 samples per channel (3000 burn-in sweeps) + post
#   DRY_RUN_SUBMIT=1 STEP=... ./retrain_ss8_a8.sh   # preview only
# Folders: /N/slate/$USER/PP-NQS/ss-projected/ss_8x8_jp<J'>/c8l8_v3/{rbm_*.bin, check.txt, dyn_cut1e-6_w8/results}
#
# Accept a state (check.txt, 128 chains x 2000 sweeps) when: var/N <~ 0.2, <S2> <~ 0.1, the "robust" E/N equals the plain E/N within its
# error (few samples beyond the clip), and E/N is below -1.567 (0.72) / -1.781 (0.80) (Pauli units; old alpha-4 short-chain values).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export ACCOUNT="${ACCOUNT:-r01859}" PART="${PART:-general}"
# Julia environment: the one already in use on Big Red (~/ss8-pkg runs there); the coworker package overrides this line.
export JULIAENV="${JULIAENV:-$HOME/file-transfer-NQS/env}"
JPS="${JPS:-0.72 0.80}"; TAG="${RUN_TAG:-v3}"; LAM="${LAMBDA:-8}"; TM="${T_MAX_DYN:-0.35}"
RUNS=""; for JP in $JPS; do RUNS+="8:$JP:1e-6:8:$TM "; done
case "${STEP:?set STEP=train, prop or contract}" in
  train)
    SIZES=8 JPS="$JPS" ALPHA=8 LAMBDA="$LAM" RUN_TAG="$TAG" SEGMENTS="${SEGMENTS:-3}" ITERS="${ITERS:-1500}" TRAIN_MEM="${TRAIN_MEM:-16G}" \
      TRAIN_NCHAINS=64 TRAIN_NBURN=100 S2SUB=2000 \
      TRAIN_EXTRA="PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20 VAR_SPIKE=10" CHECK_EXTRA="NCHAINS=128 NBURN=2000" \
      ./submit_ss_projected_large.sh ;;
  prop)
    RUNS="$RUNS" ALPHA=8 LAMBDA="$LAM" RUN_TAG="$TAG" REUSE_W=0 PROP_MEM="${PROP_MEM:-64G}" STAGE=prop ./submit_ss_projected_dynamics.sh ;;
  contract)
    for JP in $JPS; do
        D=/N/slate/$USER/PP-NQS/ss-projected/ss_8x8_jp$JP/c8l${LAM}_$TAG
        [ -f "$D/check.txt" ] && { echo "== $D/check.txt"; grep -h "E/N\|S²\|robust" "$D/check.txt"; } || echo "== $D/check.txt missing (training/check not finished?)"
        # W(t) does not depend on the state; its file labels contain alpha (a8) but not lambda, so the c8l4_v2 propagation (if any) is reused
        NEWWD=$D/dyn_cut1e-6_w8; NEWSCR=/N/scratch/$USER/PP-NQS/ss-projected/ss_8x8_jp$JP/c8l${LAM}_$TAG/dyn_cut1e-6_w8/W
        OLDW=/N/scratch/$USER/PP-NQS/ss-projected/ss_8x8_jp$JP/c8l4_v2/dyn_cut1e-6_w8/W
        if [ ! -e "$NEWWD/W" ] && [ -z "$(ls -A "$NEWSCR" 2>/dev/null)" ] && [ -d "$OLDW" ]; then
            echo "   reusing W(t) from $OLDW"
            [ "${DRY_RUN_SUBMIT:-0}" = 1 ] || { mkdir -p "$NEWWD"; ln -s "$OLDW" "$NEWWD/W"; }
        fi
    done
    NBURN="${NBURN:-3000}" N_CHUNKS="${N_CHUNKS:-80}" N_SAMPLES="${N_SAMPLES:-500}" TASK_TIME="${TASK_TIME:-48:00:00}" CHUNK_MEM="${CHUNK_MEM:-32G}" \
      RUNS="$RUNS" ALPHA=8 LAMBDA="$LAM" RUN_TAG="$TAG" REUSE_W=0 STAGE=contract ./submit_ss_projected_dynamics.sh ;;
  *) echo "STEP must be train, prop or contract"; exit 1 ;;
esac
