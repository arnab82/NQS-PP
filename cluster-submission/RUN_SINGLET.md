# Quickstart: singlet RBM ground states + magnon bands (square-lattice Heisenberg)

What this runs, per lattice size L: train a spin-singlet RBM ground state, check it, and (only if the check
passes) compute the dynamical correlations C(k,t) with Pauli propagation, for magnon bands with error bars.

## 0. One-time setup (on the cluster login node)

```bash
unzip file-transfer-NQS.zip && cd file-transfer-NQS
# Julia 1.11 (if not installed):  curl -fsSL https://install.julialang.org | sh ;  juliaup add 1.11
cd env && ./setup_env.sh            # must end with "PP-NQS environment ready"
cd ../cluster && chmod +x *.sh
```

## 1. Set your own allocation (required)

```bash
export ACCOUNT=<your slurm account> PART=<partition, e.g. general>
```
Results go to `/N/slate/$USER/PP-NQS/...` by default (IU Slate). On another system, add `BASE=<your scratch dir>`.

## 2. Submit: sizes 10, 12, 16

```bash
DRY_RUN_SUBMIT=1 ./submit_singlet_bands.sh      # prints the sbatch lines only: check them first
./submit_singlet_bands.sh                       # SIZES="10 12 16" by default; e.g. SIZES="10 12" for a subset
squeue -u $USER
```
Per size this submits: 1 training job → 1 check job → 2 arrays of 24 contraction tasks. The contraction tasks wait
for the check and start **only if the state is accepted**; otherwise they show `DependencyNeverSatisfied`.

| size | training | contraction (per task, 24 tasks × 2) |
|---|---|---|
| 10×10 | 48 cores, 96 GB, ≤ 72 h | 32 cores, 96 GB, ≤ 36 h |
| 12×12 | 48 cores, 128 GB, ≤ 96 h | 48 cores, 128 GB, ≤ 48 h |
| 16×16 | 64 cores, 220 GB, ≤ 96 h | 64 cores, 220 GB, ≤ 96 h |

## 3. Check progress

```bash
B=/N/slate/$USER/PP-NQS/singlet-bands
tail -3 $B/train/*/logs/train_*.out          # E/N, var(E)/N, <S²> every 10 iterations; "plateau" lines as it converges
cat  $B/train/*/check_*.txt                  # ACCEPTED / REJECTED per size, when training ends
sacct -u $USER -S today --format=JobID%20,JobName%12,State,Elapsed | grep -E "s2_|nqs_"
grep -l COMPLETED $B/bands/*/logs/*.out | wc -l   # finished contraction tasks (48 per size)
```
Acceptance: ⟨S²_tot⟩ < 0.05 and E/N below the previous α = 4 network (−2.68151 for 10×10, −2.67849 for 12×12;
Pauli units, H = Σ XX + YY + ZZ).

## 4. What to send back

The whole folders, per size:
- `$B/train/<L>x<L>/`: RBM files (`*.bin`, `*.sym`, `*.meta`, `*.log.csv`), `check_*.txt`, `logs/`
- `$B/bands/<L>x<L>/results/`: `nqs_corr_{xtx,ztz}_<L>x<L>_cut1e-6_w6_a8_t1_s{1..24}.csv`, `timing_*.csv`
- `$B/bands/<L>x<L>/logs/` (in case anything failed)

## Troubleshooting

- Training log ends with "keeps diverging": resubmit that size with a smaller step, e.g.
  `ETA=0.005 SIZES=<L> ./submit_singlet_bands.sh` (move the old `*.ckpt` aside first to restart from scratch).
- A check says REJECTED: report it; do not contract that state.
- A contraction task hits its time limit: resubmit with `FUSED_TIME=96:00:00 STEPS=bands SIZES=<L>
  RBM=$B/train/<L>x<L>/rbm_<L>x<L>_alpha8_s2_sym.bin ./submit_singlet_bands.sh`; finished times are kept and skipped.
- Out of memory: same, with `FUSED_MEM=<more>`.
