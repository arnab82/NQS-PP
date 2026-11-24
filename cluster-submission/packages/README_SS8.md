# Shastry–Sutherland 8×8: retrain the ground states (persistent chains) and re-contract the dynamics

Package of 23 Nov 2026 (v3). It runs three steps for the Shastry–Sutherland model on the 8×8 lattice (64 sites) at
J′/J = 0.72 and 0.80, on the IU clusters (Big Red 200 or Quartz):

1. train a new variational ground state for each coupling from scratch, and check it with long Markov chains;
2. propagate the Pauli operator W(t) to t = 0.35 (independent of the state);
3. contract W(t) with the new states (only after the checks pass).

**Why.** States trained so far (α = 4 and α = 8) looked good in training, which used short Markov chains (16 chains ×
100 sweeps per iteration). Sampled with 64 chains × 3000 sweeps, the same states put most of |ψ|² in a high-energy,
spin-contaminated region (0.72: E/N −1.44 instead of −1.575, var/N ≈ 22, ⟨S²⟩ ≈ 1.9). Training never saw that region, so
it never suppressed it, and a later continuation could not remove it. This package therefore trains **from scratch with
persistent chains**: 64 chains run 3000 sweeps from random starts once and then continue across iterations (20 sweeps per
iteration), so the gradient sees the whole distribution from the start. Spin penalty λ = 8 (on 2000 samples), α = 8,
full p4g symmetry with bond moves, 1500 iterations. The check uses 128 chains × 2000 sweeps.

## Contents

| Path | What it is |
|---|---|
| `train_projected.jl`, `check_projected.jl`, `projected.jl`, `pairproduct.jl`, `nqs_core.jl` | training and checking code |
| `cluster/retrain_ss8_a8.sh` | **the only script you run** (steps `train`, `prop`, `contract`) |
| `cluster/submit_ss_projected_large.sh`, `cluster/submit_ss_projected_dynamics.sh`, `cluster/dyn_lib.sh` | submit scripts it calls |
| `cluster/pp_nqs_fused.jl`, `cluster/pp_propagate_save.jl`, `cluster/combine_nqs_corr.jl`, … | propagation, contraction, combining |
| `env/` | Julia environment: PauliOperators pinned to github.com/nmayhall/PauliOperators.jl commit `df3430bd` |

## 1. One-time setup (login node)

Julia 1.11 through juliaup (`~/.juliaup/bin`).

```bash
tar xzf ss8_pkg_coworker_20261123.tgz -C ~          # creates ~/ss8-pkg
cd ~/ss8-pkg/env && ./setup_env.sh          # ends with "PP-NQS environment ready"
```

## 2. Submit training and propagation

```bash
cd ~/ss8-pkg/cluster && chmod +x *.sh
export ACCOUNT=<your allocation> PART=general
DRY_RUN_SUBMIT=1 STEP=train ./retrain_ss8_a8.sh   # preview: check α=8, S2_LAMBDA=8, PERSIST_CHAINS=1, TRAIN_NCHAINS=64
STEP=train ./retrain_ss8_a8.sh
STEP=prop  ./retrain_ss8_a8.sh                    # submit ONCE (a second submission restarts the propagation from t = 0)
```

| Jobs (per coupling) | Name | Resources |
|---|---|---|
| training, 3 chained segments | `ssp_8_<J′>_s1..s3` | 64 CPUs, 16 GB, 24 h each (later segments exit at once when done) |
| check (128 chains × 2000 sweeps, 40 000 samples) | `ssc_8_<J′>` | 64 CPUs, 16 GB, 6 h |
| propagation, xx and zz | `pp_xtx_…`, `pp_ztz_…` | 64 CPUs, 64 GB, ≤ 96 h (measured: ~11 GB, ~1.5 h to t = 0.35) |

## 3. Monitor

```bash
tail -3 /N/slate/$USER/PP-NQS/ss-projected/ss_8x8_jp0.*/c8l8_v3/rbm_*.log.csv     # iter, E (total, Pauli units), err, varE, acc, S2
grep -c "REVERT\|REANCHOR" /N/slate/$USER/PP-NQS/ss-projected/ss_8x8_jp0.*/c8l8_v3/logs/train_s*.out
tail -n 2 /N/scratch/$USER/PP-NQS/ss-projected/ss_8x8_jp0.*/c8l8_v3/dyn_cut1e-6_w8/W/propagate_*.csv   # t, n_terms, …, norm
```
Divide `E` and `varE` by N = 64. With persistent chains the early iterations show the true |ψ|² (high variance at first);
both E and var/N should fall steadily. `REANCHOR` lines are expected occasionally.

## 4. Accept the states, then contract

After `ssc_8_<J′>` finishes, read `/N/slate/$USER/PP-NQS/ss-projected/ss_8x8_jp<J′>/c8l8_v3/check.txt`. Accept a state when

- var(E)/N ≲ 0.2 and ⟨S²⟩ ≲ 0.1,
- the "robust" E/N agrees with the plain E/N within its error (few samples beyond the clip),
- E/N is below −1.567 (J′/J = 0.72) and −1.781 (0.80), Pauli units.

If a state fails, stop and send the check.txt and training logs back. If both pass:

```bash
cd ~/ss8-pkg/cluster && export ACCOUNT=<your allocation> PART=general
STEP=contract ./retrain_ss8_a8.sh        # prints both check summaries, then the contraction and a combine job
```
80 tasks × 500 samples per channel and coupling (64 CPUs, 32 GB, ≤ 48 h each; 3000 burn-in sweeps per chain), to
t = 0.35. To start smaller: `N_CHUNKS=40 STEP=contract ./retrain_ss8_a8.sh`; add tasks later with a new range, e.g.
`ARRAY=41-80 STEP=contract ./retrain_ss8_a8.sh` (the seed comes from the task number, so never reuse a number).

## 5. Send back

```bash
for J in 0.72 0.80; do
  cp /N/scratch/$USER/PP-NQS/ss-projected/ss_8x8_jp$J/c8l8_v3/dyn_cut1e-6_w8/W/propagate_*.csv \
     /N/slate/$USER/PP-NQS/ss-projected/ss_8x8_jp$J/c8l8_v3/dyn_cut1e-6_w8/logs/ 2>/dev/null
done
cd /N/slate/$USER/PP-NQS
tar czf ~/ss8_v3_$(date +%Y%m%d_%H%M).tgz --exclude='*.bin.ckpt' \
    ss-projected/ss_8x8_jp0.72/c8l8_v3 ss-projected/ss_8x8_jp0.80/c8l8_v3
```
A snapshot can be sent at any time (training log + check.txt is already useful); running tasks are included up to their
last finished time step.

## Notes

- Everything is written under your own `/N/slate/$USER/PP-NQS/ss-projected/` and `/N/scratch/$USER/PP-NQS/ss-projected/`.
  Scratch is purged after 30 days.
- Training segments resume automatically (`RESUME=1`), including the persistent chains (saved at every checkpoint).
