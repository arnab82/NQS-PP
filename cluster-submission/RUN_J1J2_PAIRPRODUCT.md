# J1–J2 at J2 = 0.5 with an RBM × pair-product state: how to run

Unpublished work in progress (Bachhar, Mayhall group, Indiana University). Please do not redistribute.

This package computes dynamical spin correlations of the frustrated square-lattice J1–J2 Heisenberg model at
J2/J1 = 0.5 on L×L periodic clusters (6×6 and 8×8 here):

$$
C^{aa}_j(t) = \langle\psi|\, \sigma^a_c(t)\, \sigma^a_j \,|\psi\rangle, \quad a = x, z, \qquad \text{reported as } C_{\rm iso} = \tfrac{1}{3}\big(2C^{xx} + C^{zz}\big)
$$

- **σ^a_c(t)** comes from Pauli propagation: second-order Trotter, dt = 0.05 (in 1/J_Pauli), with a coefficient
  cutoff of 1e-6 and a Pauli-weight cap of 8 or 10.
- **|ψ⟩** is a C4v-projected, translation-symmetric complex RBM (α = 8) multiplied by a pair-product factor det F
  (Nomura & Imada, PRX 11, 031034 (2021)). It has no Marshall sign prior, uses a spin penalty λ⟨S²⟩ with λ = 4, and is
  trained by minSR.
- **The contraction** is a Monte Carlo average over samples of |ψ|², split into array chunks.

Units: the code works in Pauli units, H = Σ J (XX + YY + ZZ) = 4 × the S·S Hamiltonian. Energies per site in S·S
units are the Pauli values divided by 4. Frequencies in J are Pauli frequencies divided by 4.

## 0. Setup (once)

- Julia 1.11 via juliaup (`curl -fsSL https://install.julialang.org | sh`). The job scripts put `$HOME/.juliaup/bin`
  on `PATH`.
- `cd env && bash setup_env.sh`. This instantiates `Project.toml`/`Manifest.toml`, including the pinned
  PauliOperators.jl.
- **Folders.** The scripts default to Indiana University paths. Set these on another cluster:

  | variable | default | what goes there |
  |---|---|---|
  | `J1J2_BASE_DIR` | `/N/slate/$USER/PP-NQS/j1j2-projected` | trained states, logs, combined results (a few GB) |
  | `W_ROOT` | `/N/scratch/$USER/PP-NQS` | saved propagated operators W(t), tens to hundreds of GB per run |
  | `ACCOUNT`, `PART` | `r01859`, `general` | Slurm account and partition: **set your own** |

- **Check the install** (about 5 min on 4 cores; must print `PASS`):
  ```bash
  julia --project=env -t 4 smoke_test/test_pp_contraction_4x4.jl
  ```
  On a 4×4 cluster it compares the contraction kernel, with and without the pair product, against a brute-force sum
  over the same Pauli strings on the exact state vector. Expected agreement is about 1e-14.

Every submit command below accepts `DRY_RUN_SUBMIT=1`, which prints the `sbatch` lines without submitting. Use it
first.

## 1. Ground states (training)

```bash
cd cluster
SIZES="6 8" J2S=0.5 PP=1 ./submit_j1j2_projected_large.sh
```

- `PP=1` adds the pair-product factor and sets `MARSHALL=0`. The output folder is
  `$J1J2_BASE_DIR/<L>x<L>_J20.5/c8l4_pp/`.
- **Jobs.** 6×6: one segment (32 CPUs, 16 GB, 12 h, 2000 iterations). 8×8: two chained segments (64 CPUs, 32 GB,
  24 h each, 3000 iterations). Each size ends with a check job. Override with `TRAIN_CPUS`, `TRAIN_MEM`, `TRAIN_TIME`,
  `SEGMENTS`. A rerun resumes from the last checkpoint.
- **Progress:** `tail -3 $J1J2_BASE_DIR/*_J20.5/c8l4_pp/rbm_*.log.csv` (energies there are total, Pauli units).
- **Acceptance** (`check.txt`: 100k fresh samples, ⟨S²⟩ from 20k):
  - 6×6: compare with the exact E/N = −2.015240 Pauli (−0.503810 S·S; Schulz, Ziman & Poilblanc 1996). A small
    local test with α = 4 reached +0.2 %.
  - 8×8: compare with −1.994200 Pauli (−0.49855 S·S; VMC + 1 Lanczos step, Hu, Becca, Parola & Sorella, PRB 88,
    060402 (2013)).
  - Require ⟨S²⟩ < 0.05, and that the plain and robust energy estimates in `check.txt` agree. A large difference means
    heavy-tailed local energies; do not run dynamics on such a state.
- **Known failure.** A job that dies within seconds, followed by a check that cannot find the `.sym` file, means a
  missing or stale library file. Every file in this package must be from the same version.

## 2. Propagation (does not depend on the state; can run while training)

```bash
REUSE_W=0 RUN_TAG=pp J2S=0.5 RUNS="6:1e-6:8:0.6 6:1e-6:10:0.6 8:1e-6:8:0.6 8:1e-6:10:0.6" \
  PROP_MEM=480G PROP_TIME=96:00:00 STAGE=prop ./submit_j1j2_projected_dynamics.sh
```

- **Jobs.** One job per (size, weight cap, channel): 8 jobs of 64 CPUs and 480 GB. They need large-memory nodes.
- **W(t) is saved after every step**, to `$W_ROOT/.../W`.
- **If a job hits its memory or time limit, it keeps every step already written**, and the later stages use those
  times. Expect w10, and 8×8 at w8, to stop before t = 0.6. For reference, at t = 0.4, 6×6 w8 needed about 200 GB and
  8×8 w8 about 350 GB.
- **Keep `REUSE_W=0`.** Operator files are labelled without `t_max`, and propagation is not resumable, so without it
  the runs would reuse older t ≤ 0.4 files.
- **Progress:** `tail -n 2 $W_ROOT/.../W/propagate_*.csv`. A `DONE_<label>` file marks a finished propagation.

## 3. Contraction (after the state passes §1 and its propagation exists)

```bash
REUSE_W=0 RUN_TAG=pp J2S=0.5 RUNS="6:1e-6:8:0.6 6:1e-6:10:0.6 8:1e-6:8:0.6 8:1e-6:10:0.6" \
  STAGE=contract ./submit_j1j2_projected_dynamics.sh
```

- **Chunks:** 24 per channel. 6×6 uses 2000 samples per chunk, 8×8 uses 500. Each chunk is 64 CPUs, 200 GB, 24 h.
- **A combine step follows automatically**, writing `results/nqs_corr_{xtx,ztz}_<label>_combined.csv`.
- **More samples later:** `ARRAY=25-48 … STAGE=contract …` with the same `RUNS`. The saved W(t) are kept on scratch;
  scratch is purged after 30 days at IU.
- **The pair-product factor is supported by the fast projected contraction only** (`PROJECTED=1 PROJ_FAST=1`, the
  script default).
- **The `.pp` file is loaded automatically.** The driver loads `<stem>.pp` and turns the Marshall prior off when
  `<stem>.ppmeta` says `MARSHALL=0`.
- **Cost.** The pair product multiplies each Pauli flip-group term by det F′/det F, a rank-2a determinant update
  from the stored inverse. Measured per sample (xx channel, 1e-6 + w8), the contraction is 1.37× the plain-RBM cost
  on 6×6 (5.7 s vs 4.2 s at t = 0.15) and 1.48× on 8×8 (3.4 s vs 2.3 s at t = 0.10).

## 4. What to send back

For each size and weight cap:
- `results/*_combined.csv` and `results/geometry_*.csv`;
- `check.txt`, `rbm_*.log.csv` and `logs/`.

Not the W(t) files.

## Options worth knowing

- **`PP_SINGLET=1`** keeps the pairing symmetric, f(x,y) = f(y,x), so the pair product is an exact singlet. It is
  **off by default**: on 4×4 it gave a worse state (+5.2 % vs +0.68 %, ⟨S²⟩ 0.15 vs 0.03).
- **`INIT_FROM=<stem>`** warm-starts from another run's `.sym` (and `.pp` with `PP=1`), e.g. J2 = 0.45 → 0.5 on the
  same L. Use it with one size and one J2.
- **`ELOC_CLIP`** (default 5) clips local energies in the training force at 5 × the mean absolute deviation. The
  logged energy is unclipped.
- **`DELETE_W=1`** deletes W(t) after a successful combine. The default keeps them.
