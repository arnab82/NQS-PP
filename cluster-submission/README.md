> **In the NQS-PP repo:** this folder is the package that is rsynced to the cluster. Its library files are copied from
> `../code/` (the canonical source) by `../code/sync_to_cluster_package.sh`; edit `code/`, then sync.

# PP-NQS on the cluster: hand-off package

Dynamical spin correlations of the 2D square-lattice Heisenberg antiferromagnet
(L×L, periodic boundaries, H = Σ_⟨ab⟩ (X_aX_b + Y_aY_b + Z_aZ_b)):

$$
C_j(t) = \langle\psi|\, X_c(t)\, X_j \,|\psi\rangle \qquad \text{for a source site } c \text{ and every site } j
$$

- X_c(t) comes from **Pauli propagation** (PP), with second-order Trotter and coefficient/weight truncation.
- |ψ⟩ is the ground state as a **neural quantum state**: a translation- and spin-flip-symmetric
  RBM with the Marshall sign, trained by minSR.
- The contraction is a Monte Carlo average over RBM samples. It includes **every** Pauli string; PP-MPS
  instead drops more than 99% of them with its MPO clip.
- **Two channels are computed**: C^xx = ⟨X_c(t)X_j⟩ and C^zz = ⟨Z_c(t)Z_j⟩. The RBM (in the Z basis) breaks spin-rotation
  symmetry: its in-plane order is too strong (8×8: long-range ⟨XX⟩ is about 2.4× ⟨ZZ⟩, while the exact singlet has them
  equal). The reported result is the rotation average **C_iso = (2 C^xx + C^zz)/3**, which equals the true C^xx for an
  SU(2)-symmetric state. On 4×4 it is about 3× closer to exact than C^xx alone (max error 0.001–0.004).

The output feeds PSD-Prony (S(q, ω) via PSD-Toeplitz denoising and ESPRIT).

**Current campaign: 8×8, 10×10, 12×12.** If those beat PP-MPS, continue to 14×14 … 20×20 (see §6).

---

## 1. Contents

```
file-transfer-NQS/
├── README.md
├── nqs_core.jl                    RBM, symmetric RBM, Metropolis sampler, SR/minSR
├── env/
│   ├── Project.toml               PauliOperators pinned to nmayhall/PauliOperators.jl@df3430bd ("bitint")
│   └── setup_env.sh               one-time install
├── cluster/
│   ├── submit_pp_nqs_fused.sh     <- MAIN ENTRY POINT: train -> fused -> post, per lattice size
│   ├── run_train_rbm.sh   + train_rbm.jl       symmetric RBM ground state (SYMMETRIC=1)
│   ├── run_pp_nqs_fused.sh + pp_nqs_fused.jl   propagate X_c(t) + contract, one sample chunk per array task
│   ├── combine_nqs_corr.jl                     pools the sample chunks
│   ├── symmetrize_corr.py                      D4 (point-group) averaging of C(r,t)
│   ├── isotropic_corr.py                       C_iso = (2 C^xx + C^zz)/3
│   ├── pp_nqs_lib.jl                           shared code
│   └── nqs_corr.jl, run_nqs_corr.sh, submit_pp_nqs_campaign.sh   older route: reads a PP-MPS CSV
├── trained/rbm_8x8_alpha4_sym.bin 8×8 symmetric RBM trained on a laptop (600 iterations, E/N = −0.67211)
├── pp_build/                      PP-MPS build scripts (only needed for the older CSV route)
└── smoke_test/                    4×4 end-to-end test against exact results
```

Keep this layout: `cluster/*.jl` load `../nqs_core.jl`.

## 2. One-time setup (login node)

```bash
# Julia 1.11 via juliaup, if not installed:  curl -fsSL https://install.julialang.org | sh ; juliaup add 1.11
cd file-transfer-NQS/env && ./setup_env.sh          # prints "PP-NQS environment ready"
cd ../smoke_test && JULIAENV=$PWD/../env THREADS=4 ./run_smoke_test.sh
```

The smoke test takes about 2 minutes and must end with `SMOKE TEST PASSED` twice (the CSV route and the fused route).
The post-processing step needs `python3` with numpy and pandas. If they're not on the default path, load the
cluster's Python module or a conda environment.

## 3. Submit the 8×8, 10×10, 12×12 campaign

```bash
cd file-transfer-NQS/cluster
export ACCOUNT=<slurm_account> PART=<partition>
export BASE_DIR=/N/slate/$USER/PP-NQS                  # outputs: $BASE_DIR/<L>x<L>/
export PSD_PRONY_DIR=/path/to/PSD-Prony                # optional: also compute S(q,ω)

DRY_RUN_SUBMIT=1 SIZES="8 10 12" ./submit_pp_nqs_fused.sh     # inspect the sbatch lines first
SIZES="8 10 12" ./submit_pp_nqs_fused.sh
```

For each size this submits three jobs, each waiting for the previous one:

| job | what | default resources (8 / 10 / 12) |
|---|---|---|
| `nqs_train_<L>` | symmetric RBM, α = 4, minSR, 800 / 1000 / 1200 iterations | 16c 32G 24h / 32c 64G 48h / 32c 96G 48h |
| `nqs_xtx_<L>`, `nqs_ztz_<L>` | one array per channel, `SAMPLE_N_CHUNKS = 4` tasks × 20k samples each; propagate X_c(t) / Z_c(t) to t = 0.4 and contract. ztz is cheaper | 32c 64G 24h / 32c 96G 24h / 48c 128G 48h |
| `nqs_post_<L>` | per channel: combine + D4-symmetrise; then C_iso; PSD-Prony on C_iso and on C^xx (paper style, t ≤ 0.35, `points = L/2+1`) | 4c 16G 4h |

To skip 8×8 training and use the shipped RBM:
`RBM_FILE_8X8=$PWD/../trained/rbm_8x8_alpha4_sym.bin SIZES="8 10 12" ./submit_pp_nqs_fused.sh`.

Useful overrides:

| variable | default | meaning |
|---|---|---|
| `SIZES` | `8 10 12` | lattice sizes L |
| `STAGES` | `train fused post` | any subset; e.g. `fused post` with an existing RBM |
| `RBM_FILE_<L>X<L>` | `$BASE_DIR/<L>x<L>/rbm_<L>x<L>_alpha4_sym.bin` | use an existing RBM (training is also skipped if this file exists; `FORCE_TRAIN=1` retrains) |
| `ALPHA` | `4` | hidden-unit density (α·N trainable parameters with the symmetric RBM) |
| `TRAIN_ITERS`, `TRAIN_SAMPLES` | per size, `4000` | training length / samples per iteration |
| `PAULI_CUTOFF`, `WEIGHT_TRUNCATION` | `1e-6`, `6` | PP truncation; same as the PP-MPS w6 runs |
| `T_MAX`, `DT`, `SOURCE_SITE` | `0.4`, `0.05`, `1` | time grid and source site c |
| `N_SAMPLES`, `SAMPLE_N_CHUNKS` | `20000`, `4` | samples per task × tasks (80k in total) |
| `PSD_TMAX` | `0.35` | PSD-Prony fit window |
| `OBSERVABLES` | `xtx ztz` | channels; both are needed for C_iso |

## 4. Outputs (`$BASE_DIR/<L>x<L>/`)

| file | content |
|---|---|
| `rbm_<L>x<L>_alpha4_sym.bin` (+ `.sym`, `.log.csv`, `.meta`, `.ckpt`) | trained RBM. `.bin` holds the expanded parameters used by the correlation jobs; `.log.csv` is the energy per iteration |
| `results/nqs_corr_<obs>_<tag>_t1_s<k>.csv` | C_j(t) per channel (`xtx`, `ztz`) and sample chunk k |
| `results/timing_<obs>_<tag>_s<k>.csv` | per time step: number of Pauli strings, flip groups, wall time of propagation and contraction, peak memory |
| `results/nqs_corr_<obs>_<tag>_combined.csv` | pooled C_j(t) per channel |
| `results/<obs>_<tag>_D4sym.csv` | the same, D4-symmetrised |
| `results/iso_<tag>_D4sym.csv` | **the result: C_iso(r, t)** (time, site, Re, Im, err_Re, err_Im, …) |
| `results/*_bz_paper.csv`, `*_poles.csv`, `*_signals.csv` | PSD-Prony S(q, ω), poles ω(k) and the extended C(k, t), for C_iso and C^xx (if `PSD_PRONY_DIR` was set) |
| `logs/` | SLURM logs |

`<tag>` = `<L>x<L>_cut1e-6_w6_a4`. The jobs are restartable: training resumes from `.ckpt`, and a fused
task skips times already written.

## 5. Checks before trusting the numbers

1. **Ground-state energy** (last lines of `logs/train_*.out`, column `E/N(S·S)`) vs QMC for the L×L
   PBC lattice: −0.67349 (8×8), −0.67155 (10×10), −0.67069 (12×12), −0.66944 (∞). The local 8×8 run
   (α = 4, 600 iterations) reached −0.6721, about 0.2% high. If E/N is more than about 0.5% above QMC,
   retrain with more iterations or `ALPHA=8`. These QMC values are recalled, not re-checked; the 4×4 value
   from the same series matches exact diagonalisation. Verify them against the QMC literature
   (e.g. Sandvik's SSE results) before citing.
2. **Acceptance** in the training log stays around 0.25–0.35. If it drops toward 0 the state collapsed:
   retrain with a smaller `ETA`.
3. **Sum rule:** Σ_j C_j(t) = 0 exactly (singlet). `symmetrize_corr.py` and `isotropic_corr.py` print it.
   It should be ≲ 0.01 (C^zz gives 0 exactly by S^z conservation). The earlier non-symmetric 10×10 RBM gave 0.06 for C^xx.
4. **Anisotropy:** compare C^xx and C^zz at t = 0 (equal-time correlations). Their difference measures how far the RBM is
   from SU(2) symmetric. C_iso removes the bias to first order; a large difference means more training or a larger α.
5. **t = 0:** C_j(0) = equal-time correlations. They should be 1 at j = c and alternate in sign (Néel), and
   can be compared with QMC.
6. **Error bars:** `err_*` ≈ 0.003–0.006 with 80k samples. Raise `SAMPLE_N_CHUNKS` for less.

## 6. Larger lattices (14×14 … 20×20), after the first campaign

The Pauli operator stays inside its light cone up to t ≈ 0.5, so its size is roughly independent of L
(measured: identical on 10×10 and 12×12). What grows is the contraction (number of sites j × RBM size).
The script already has per-size resource defaults up to 20×20:

```bash
SIZES="14 16" ./submit_pp_nqs_fused.sh
SIZES="18 20" ./submit_pp_nqs_fused.sh
```

Before running L ≥ 14, two planned improvements cut the cost substantially: computing only the j in the D4
wedge, about 8× less contraction, and a cheaper RBM ratio for training. Ask Arnab before submitting these.

## 7. Expected cost (from measurements; 10×10 unless noted)

| item | value |
|---|---|
| Pauli strings / flip groups at t = 0.35 (cutoff 1e-6, w6) | 8.4M / 114k (0.4: 13M / 158k) |
| contraction | ≈ 7.5 µs per (sample, flip group) per thread at α = 2; ≈ 2× that at α = 4 |
| fused task, 10×10, 20k samples, t ≤ 0.4 | ≈ 35 core-hours → about 1–1.5 h on 32 cores |
| 12×12 | ≈ 2× the 10×10 cost |
| PP-MPS 8×8 for comparison (from its logs) | 4,538 min (75 h) on 16 cores at t = 0.30 with clip 1e-3, keeping < 1% of the strings |

## 8. Troubleshooting

- `RBM_FILE not found` in a fused task: training failed or is still running. See `logs/train_*.out`.
- Out of memory in a fused task at late t: raise the fused memory (edit `size_defaults` in
  `submit_pp_nqs_fused.sh`), or set `MAX_TERMS` to stop cleanly.
- `t = 0 row is not X_c` (older CSV route only): the CSV was built for another `SOURCE_SITE`.
- Questions about the physics or conventions: Arnab.

## 9. J1–J2 large clusters: C4v-projected α = 8, λ = 4 (`cluster/submit_j1j2_projected_large.sh`)

```bash
export ACCOUNT=<account> PART=general
DRY_RUN_SUBMIT=1 ./cluster/submit_j1j2_projected_large.sh      # check the sbatch lines
./cluster/submit_j1j2_projected_large.sh                        # L = 6 8 10 12, J2 = 0.5 0.2
SIZES=6 J2S=0.5 ./cluster/submit_j1j2_projected_large.sh        # 6×6 control vs Schulz–Ziman–Poilblanc 1996
```

- Samples per iteration and all-pairs S² subset grow with L (8000/12000/16000, doubled after 60 %; S² on 8000).
- Memory is small (< 6 GB at 12×12): the update is solved as a P × P SR system when samples > parameters (identical
  to minSR). The default --mem is 32–64G; `MEM=220G` works but is not needed. CPU time is the cost.
- Each training is chained segments with `RESUME=1` (checkpoint every 25 iterations; `<stem>.done` when finished),
  followed by `check.txt`: 100k fresh samples, all-pairs ⟨S²⟩ on 20k, ΔE vs the named reference where one exists.
- Progress: `tail -3 $BASE_DIR/*/c8l4/rbm_*.log.csv` (columns iter,E,err,varE,acc,S2; E is the total, Pauli units).

## 10. Dynamics of the projected states: propagate once, contract in chunks

`cluster/submit_j1j2_projected_dynamics.sh` and `cluster/submit_bilayer_projected_dynamics.sh` (shared stages in
`cluster/dyn_lib.sh`). The operator W(t) is propagated **once** per run and channel (`pp_propagate_save.jl`), saved to
Slate after every time step, and the sample chunks only contract it (`pp_nqs_fused.jl` with `W_DIR`; identical results
to propagating inside the chunk, tested on 4×4). Slate is shared by Quartz and Big Red 200.

| stage | what | where | needs |
|---|---|---|---|
| `STAGE=prop` | one job per run × channel, writes `dyn_*/W/W_<label>_t<step>.bin` and `DONE_<label>` | Quartz (500 GB) for w8; w6 and 12×12 bilayer 5e-6 fit 240 GB | nothing (not the trained state) |
| `STAGE=contract` | chunk arrays (contraction only) + post (combine, then delete W unless `KEEP_W=1`) | Big Red 200 or Quartz (200G) | finished state (`<stem>.done`) and a finished or queued propagation |

```bash
export ACCOUNT=<account> PART=general
# now, on Quartz (does not need the trainings):
STAGE=prop ./cluster/submit_j1j2_projected_dynamics.sh
STAGE=prop ./cluster/submit_bilayer_projected_dynamics.sh
# when trainings and propagations are done, on either machine:
STAGE=contract ./cluster/submit_j1j2_projected_dynamics.sh
STAGE=contract ./cluster/submit_bilayer_projected_dynamics.sh
```

States that are not finished are skipped with a message (rerun `STAGE=contract` later). A propagation that outgrows its
memory (MAX_TERMS) or the 96 h walltime keeps every step written; the chunks contract up to the last saved time.
Contraction uses the fast projected path (`PROJ_FAST=1`): one site per point-group orbit around the source and
table-based ratios, identical to the generic path at those sites and ~6× faster. Defaults and estimates per run are at
the top of each script (bilayer: 500 samples × 24 / 20 / 16 / 12 chunks for L = 6 / 8 / 10 / 12).

## 11. Square bilayer singlets (`submit_bilayer_projected_large.sh`)

Same recipe as the J1–J2 runs: C4v-projected complex RBM α = 8, λ = 4, cold start (4×4 vs our SSE QMC: real state
+0.052 %, ⟨S²⟩ 0.013; complex state at the SSE energy with ⟨S²⟩ ≈ 0 within 100 iterations). Training L = 6, 8, 10, 12
fits 240 GB nodes. 6×6 has no SSE reference yet: run
`julia bilayer_tools/sse_bilayer.jl 6 1.0 BETA=96 NEQ=20000 NMEAS=200000` and pass `E_REF6=<4 × E/N>` (Pauli units).
