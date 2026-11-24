# J1–J2 model at J2/J1 = 0.3: extra PP-NQS samples on 8×8 and 6×6

Package of 23 Nov 2026. It adds independent samples to two dynamics runs that are already in progress elsewhere, using
the same trained states, truncation and window, but **new task numbers** (the random seed of a task is 1 + 1000 × task
number, so the new tasks never repeat existing samples):

| Lattice | Tasks per channel (xx and zz) | Samples per task | Already run elsewhere |
|---|---|---|---|
| 8×8 | 201–260 | 500 | 1–177 |
| 6×6 | 25–48 | 2000 | 1–24 |

Settings: C4v-projected complex RBM, α = 8 (trained states in `states/`), Pauli cutoff 10⁻⁶, weight cap 8, dt = 0.05,
t ≤ 0.30. Each run first propagates the operator W(t) (independent of the state, deterministic: identical to the W(t)
used elsewhere), then the contraction tasks start automatically.

## 1. One-time setup (login node)

Julia 1.11 through juliaup (`~/.juliaup/bin`).

```bash
tar xzf j1j2_03_pkg_coworker_20261123.tgz -C ~          # creates ~/j1j2-03-pkg
cd ~/j1j2-03-pkg/env && ./setup_env.sh       # downloads and precompiles PauliOperators (nmayhall/PauliOperators.jl @ df3430bd)
```

## 2. Place the states and submit

```bash
cd ~/j1j2-03-pkg/cluster && chmod +x *.sh
export ACCOUNT=<your allocation> PART=general
STEP=place ./run_j1j2_03_extra.sh                    # copies states/ into /N/slate/$USER/PP-NQS/j1j2-projected/<L>x<L>_J20.3/c8l4/
DRY_RUN_SUBMIT=1 STEP=submit ./run_j1j2_03_extra.sh  # preview: arrays 201-260 (8x8) and 25-48 (6x6)
STEP=submit ./run_j1j2_03_extra.sh
```

| Jobs | Name | Resources | Typical time |
|---|---|---|---|
| propagation 8×8 (xx, zz) | `pp_{xtx,ztz}_8x8_J20.3_…` | 64 CPUs, 200 GB, ≤ 48 h | a few hours (~100 GB) |
| contraction 8×8 | `pc_{xtx,ztz}_8x8_J20.3_…`, tasks 201–260 | 32 CPUs, 64 GB, ≤ 4 h | xx ≈ 2 h, zz ≈ 0.7 h |
| propagation 6×6 (xx, zz) | `pp_{xtx,ztz}_6x6_J20.3_…` | 64 CPUs, 128 GB, ≤ 24 h | shorter than 8×8 |
| contraction 6×6 | `pc_{xtx,ztz}_6x6_J20.3_…`, tasks 25–48 | 32 CPUs, 96 GB, ≤ 12 h | ≈ 7 h |
| combine (one per size) | `po_…` | 2 CPUs | minutes |

The contraction arrays wait for their propagation (`afterany`). The propagation needs a 256 GB node; on Quartz the
same settings fit.

## 3. Monitor

```bash
tail -n 2 /N/slate/$USER/PP-NQS/j1j2-projected/*_J20.3/c8l4/dyn_cut1e-6_w8/W/propagate_*.csv   # t, n_terms, …, norm
ls /N/slate/$USER/PP-NQS/j1j2-projected/*_J20.3/c8l4/dyn_cut1e-6_w8/results/ | wc -l
```
(If `W/` is not under Slate it is on `/N/scratch/$USER/PP-NQS/j1j2-projected/…` — the scripts pick scratch for large W.)

## 4. Send back

A snapshot can be sent at any time; running tasks are included up to their last finished time step. W(t) is not needed.

```bash
cd /N/slate/$USER/PP-NQS
tar czf ~/j1j2_03_extra_$(date +%Y%m%d_%H%M).tgz \
    j1j2-projected/8x8_J20.3/c8l4/dyn_cut1e-6_w8/results j1j2-projected/8x8_J20.3/c8l4/dyn_cut1e-6_w8/logs \
    j1j2-projected/6x6_J20.3/c8l4/dyn_cut1e-6_w8/results j1j2-projected/6x6_J20.3/c8l4/dyn_cut1e-6_w8/logs
```

## Notes

- Never rerun a task number that has already run anywhere (it reproduces the same samples). For more samples use a
  new range, e.g. `ARR8=261-320 STEP=submit ./run_j1j2_03_extra.sh`. The script does not propagate again when W(t) is
  finished (`DONE_*`) or its propagation is still queued, and it does not submit a contraction array while an array of
  the same name is still in the queue; add `FORCE_SUBMIT=1` to submit the new range alongside it.
- Everything is written under your own `/N/slate/$USER/PP-NQS/` (and `/N/scratch/$USER/PP-NQS/`); nothing else is touched.
