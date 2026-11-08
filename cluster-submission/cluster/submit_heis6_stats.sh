#!/bin/bash
#
# 6×6 Heisenberg, singlet RBM: how far can samples alone take the rank-2 X point?
# Laptop (2 × 10k): ω(X) = 2.26 ± 0.14 J (t ≤ 0.35); error ∝ 1/√samples, so ±0.04 J (enough to tell the X dip, ≈ 2.2 J,
# from flat spin waves, 2.32 J) needs ~240k samples. This runs N_CHUNKS (24) × 10k samples per channel.
#
# State (in ../6x6 — copy that folder to the cluster; both accepted by check_rbm_state.jl, 20k fresh samples):
#   default    rbm_6x6_alpha8_s2_sym.bin    real α = 8, λ = 4 → 8   E/N −2.71210, var/N 0.085, ⟨S²⟩ 0.024
#   COMPLEX=1  rbm_6x6_alpha8_c_s2_sym.bin  complex α = 8, λ = 4    E/N −2.71263, var/N 0.058, ⟨S²⟩ 0.018
#   STATE=old  rbm_6x6_alpha4_old_sym.bin   old real α = 4, no penalty   E/N −2.7099, ⟨S²⟩ 0.095 (reference, same analysis)
# Settings: 1e-6 + weight ≤ W (W = 6 default; W=8 for the truncation check, W=0 = no cap), t ≤ 0.4, dt 0.05, fresh samples at every t, channels xtx + ztz.
#
#   export ACCOUNT=r01859 PART=general                   # BASE defaults to /N/slate/$USER/PP-NQS/heis6-stats
#   DRY_RUN_SUBMIT=1 ./submit_heis6_stats.sh             # print the sbatch lines only
#   ./submit_heis6_stats.sh                              # real state
#   COMPLEX=1 ./submit_heis6_stats.sh                    # complex state (≈ 2–4× the time per task)
#   STATE=old ./submit_heis6_stats.sh                    # the old α = 4 state, same 24 × 10k analysis (error bars for it)
#   W=8 ./submit_heis6_stats.sh                          # same state, 1e-6 + weight ≤ 8 (≈ 2–4× the w6 cost)
#   N_SAMPLES=40000 ./submit_heis6_stats.sh              # bigger chunks: 24 × 40k (time limit scales with N_SAMPLES)
# Output: $BASE/<real|complex>_w<W>_ns<N>k/6x6/results/nqs_corr_{xtx,ztz}_6x6_cut1e-6_w<W>_a8_t1_s{1..24}.csv (+ timing, logs)
# Post locally: NQS/heisenberg_sizes/s2_test/post_heis6_stats.sh <copied results dir> <tag>
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
COMPLEX="${COMPLEX:-0}"; W="${W:-6}"; NS="${N_SAMPLES:-10000}"; STATE="${STATE:-new}"
kind="$([ "$STATE" = old ] && echo old_a4 || { [ "$COMPLEX" = 1 ] && echo complex || echo real; })_w${W}_ns$((NS / 1000))k"   # real_w6_ns10k, old_a4_w6_ns10k, …
RBM="$(cd .. && pwd)/6x6/rbm_6x6_alpha8$([ "$COMPLEX" = 1 ] && echo _c || true)_s2_sym.bin"
AL=8; [ "$STATE" = old ] && { RBM="$(cd .. && pwd)/6x6/rbm_6x6_alpha4_old_sym.bin"; AL=4; COMPLEX=0; }
[ -f "$RBM" ] || { echo "missing $RBM"; exit 1; }
BASE="${BASE:-/N/slate/$USER/PP-NQS/heis6-stats}"
export ALPHA=$AL COMPLEX RESAMPLE=1 MAX_TERMS=0
base=12; { [ "$COMPLEX" = 1 ] || [ "$W" != 6 ]; } && base=48           # hours per 10k samples per task
HOURS=$(( base * ((NS + 9999) / 10000) )); [ "$HOURS" -gt 96 ] && HOURS=96
SIZES=6 STAGES=fused BASE_DIR="$BASE/$kind" RBM_FILE_6X6="$RBM" OBSERVABLES="${OBSERVABLES:-xtx ztz}" \
    PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION="$W" T_MAX="${T_MAX:-0.4}" DT=0.05 \
    N_SAMPLES="$NS" SAMPLE_N_CHUNKS="${N_CHUNKS:-24}" \
    FUSED_CPUS="${FUSED_CPUS:-$([ "$W" = 6 ] && echo 16 || echo 32)}" FUSED_MEM="${FUSED_MEM:-$([ "$W" = 6 ] && echo 32G || echo 96G)}" \
    FUSED_TIME="${FUSED_TIME:-$HOURS:00:00}" \
    ./submit_pp_nqs_fused.sh
