# TDVP-NQS vs PP-NQS on the 8×8 square Heisenberg torus — same ground state (package, 2026-11-18)

Two ways of computing the spin correlator C^zz_j(t) = ⟨ψ₀|Z_c(t) Z_j|ψ₀⟩ from the **same** neural-network ground state ψ₀:

| | evolves | time step | samples | output |
|---|---|---|---|---|
| **TDVP-NQS** (NetKet) | the network state Z_c|ψ₀⟩, by the time-dependent variational principle | RK4, δt = 0.005 (production) and 0.05 (check) | 3 seeds × 4096 per step | `results/tdvp/` |
| **PP-NQS** (Julia, PauliNQS) | the operator Z_c(t) by Pauli propagation; ψ₀ fixed | 2nd-order Trotter, δt = 0.05 | 3 tasks × 4096 per time | `results/ppnqs/` |

Model: H = Σ_⟨ij⟩ (XX + YY + ZZ) (Pauli matrices), periodic 8×8, t ≤ 0.4 in these units.
Ground state (`state/`): complex RBM, α = 8, filters shared over translations (512 parameters), zero biases, Marshall sign;
E/N = −2.68959(26) (+0.16 % vs QMC), ⟨S²⟩ = 0.058 (`state/check_8x8_a8_c.txt`). `rbm_8x8_alpha8_c_s2_sym.bin` is the file PP-NQS
reads; `ours_8x8.txt` is the same state exported for NetKet (`tdvp/ours_rbm.py` rebuilds it and checks log ψ against the export,
agreement 1e-13).

## Requirements
- Slurm cluster; nodes with 64 cores and 200 GB (TDVP; PP-NQS, optional: 128 GB).
- Python ≥ 3.11 for NetKet; Julia 1.11 for PauliNQS; internet once (pip, Julia packages, PauliOperators from GitHub).
- ~2 GB disk for code/state; results are small (CSV, < 100 MB).

## Setup (once, on a login node)
```bash
cd tdvp && ./setup_env.sh && cd ..                          # NetKet venv at $HOME/netket-env (VENV=... to choose)
curl -fsSL https://install.julialang.org | sh               # juliaup, if Julia 1.11 is not installed
juliaup add 1.11
cd NQS-PP && julia +1.11 --project=. -e 'using Pkg; Pkg.instantiate(); Pkg.precompile()' && cd ..
./smoke_test.sh                                             # a few minutes; see below for what it should print
```
Smoke test: TDVP must print `GS: PP-NQS state ... 'tie_err': 0.0, 'max_logpsi_dev': ~1e-13` and `GS: E/N = -2.69…`;
PP-NQS must finish `t = 0.100` with C_c(t) ≈ 0.615 − 0.544i (64 samples, so ±0.05); a crash means the environment is not set up.

## Run
```bash
DRY=1 ACCOUNT=<acct> PART=<partition> ./submit_tdvp.sh       # print the sbatch lines first
ACCOUNT=<acct> PART=<partition> ./submit_tdvp.sh             # 2 drivers × (3 seeds at δt = 0.005 + 1 seed at δt = 0.05) = 8 jobs
```
**Only the TDVP jobs are needed.** The PP-NQS side already exists for this state (δt = 0.05, 190 000 samples in 19 tasks of
10 000). `submit_ppnqs.sh` / `ppnqs_task.sh` are included only to reproduce it if asked (`ACCOUNT=<acct> ./submit_ppnqs.sh`:
3 tasks × 4096 samples); the PP-NQS smoke test is still useful as an install check but can be skipped (`./smoke_test.sh tdvp`).
Expected cost (64 cores): TDVP ≈ 730 s per RK4 step at 4096 samples → δt = 0.005: 80 steps ≈ 16 h; δt = 0.05: 8 steps ≈ 2 h.
PP-NQS: propagation to t = 0.4 plus contraction, a few hours per task (the timing file records it).
Progress: `grep -hE '^t =|RESULT' logs/tdvp_*.out` (each line has E/N of the evolving state: it is conserved exactly, so a
drift is the TDVP error) and `tail logs/ppnqs_*.out`.

The δt = 0.05 TDVP runs are a check, not production: on 4×4 (exact sums, no sampling) TDVP at δt = 0.05 loses 84 % of the
fidelity with the exact state in the first step, while δt = 0.005 keeps 97 % to t = 0.4. These runs test whether the same
happens on 8×8.

## Send back
The whole `results/` folder and `logs/`:
- `results/tdvp/out_L8_J20.0_dt*_ns4096_{tdvp,schmitt}_ours*_{corr,steps,geometry}.csv` and the `RESULT` lines in `logs/`
  (wall times per step and in total);
- only if the optional PP-NQS part was run: `results/ppnqs/nqs_corr_ztz_8x8_cut1e-6_w8_a8_t1_s{1,2,3}.csv`, `timing_*.csv`, `geometry_*.csv`.
Do not change task ids or seeds between reruns (they set the samples); a rerun of a finished task skips completed times.
