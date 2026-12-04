# Things to run (8×8 and smaller; 10×10 is in the hand-off package)

Run from `~/file-transfer-NQS/cluster` with `export ACCOUNT=r01859 PART=general`. Dry-run first
(`DRY_RUN_SUBMIT=1` in front of the same command). Move an item to "Submitted" with its job IDs once it is in the queue.
Check progress with `FILTER=8x8 bash pp_status.sh 4`.

**Protocol (agreed 2026-11-13):** first (lowest) pole only, window t·J ≈ 1.0 (t ≤ 0.25, 6 points) checked at t·J ≈ 1.2
(t ≤ 0.3); a window counts only if the operator keeps its norm (retained Σ|c|² ≥ 98 %, user 2026-11-14; logged in propagate_*.csv,
w_norm.jl for older operators). New runs therefore need t ≤ 0.3 only; wider error bars → more contraction tasks, not
longer times. P2 (6×6 split propagation to t = 0.5) is not needed: cancel 12848858–12848863 on Quartz.

## Fix now (2026-11-14)
- J2 = 0.55 training segment 2 (8991641) crashed at start (Bus error, train_projected.jl:63) but the job still holds its
  node. `scancel 8991641`: segment 3 (8991642, afterany) then starts and resumes from iteration 1666 with the fixed sampler.
- Bilayer 8×8 combine produced empty `*_combined.csv` (header only); the analysis pools the 13 task files instead.

## Contractions

### C1. J1–J2 8×8, J2 = 0.5, w10 (spin-parity state `c8l4_pp_sp`), Big Red: ready now
The w10 W(t) is under `c8l4_pp` on scratch (W(t) does not depend on the state), so link it into the `pp_sp` folder.
Only the w8 contraction is queued (8990420/8990421, post 8990422). The tasks wait for `jc_8_0.5_pp_sp`. With
t ≤ 0.35 they only read finished steps while the Quartz propagation is still running.
```bash
S=/N/slate/$USER/PP-NQS/j1j2-projected/8x8_J20.5
mkdir -p $S/c8l4_pp_sp/dyn_cut1e-6_w10
ln -s /N/scratch/$USER/PP-NQS/j1j2-projected/8x8_J20.5/c8l4_pp/dyn_cut1e-6_w10/W $S/c8l4_pp_sp/dyn_cut1e-6_w10/W
STAGE=contract J2S=0.5 RUN_TAG=pp_sp RUNS="8:1e-6:10:0.35" ./submit_j1j2_projected_dynamics.sh
```

### C2. J1–J2 8×8, J2 = 0.45 and 0.55, w10, Big Red: after T1 and P1
Before submitting, check that both of these are true:
- `check.txt` exists, or `jc_8_0.45_pp_sp` / `jc_8_0.55_pp_sp` is in the Big Red queue.
- The propagation has reached t = 0.35: `prop t = 0.35` in `FILTER=8x8_J20.4 bash pp_status.sh 4` (same for `8x8_J20.5`).
```bash
STAGE=contract RUN_TAG=pp_sp J2S="0.45 0.55" RUNS="8:1e-6:10:0.3" ./submit_j1j2_projected_dynamics.sh
```

### C3. PP-QMC vs PP-NQS, square Heisenberg 8×8 (the one PP-QMC comparison), Big Red
User decision 2026-11-12: compare PP-QMC (valence-bond projector QMC ground state) with PP-NQS on 8×8 square only.
The PP-NQS 8×8 run (complex α = 8, λ = 4, 1e-6 + w8, t ≤ 0.4, 19 chunks × 10k) used the fused script, so its W(t) was
never saved. Step 1 writes the identical W(t) (same Hamiltonian term order via NX/NY; bond set checked equal to
LATTICE=square), about 2 h and 45 GB per channel. Needs on Big Red: `cluster/submit_square_projected_dynamics.sh` (new),
the updated `qmc/` and `cluster/pp_qmc_contract.jl` (fast kernel). Run from the package's `cluster/` folder.
```bash
./submit_square_projected_dynamics.sh
```
After `DONE_xtx_square_8x8_cut1e-6_w8_a8` and `DONE_ztz_…` appear in
`/N/scratch/$USER/PP-NQS/square-projected/square_8x8/c8l4/dyn_cut1e-6_w8/W/`:
```bash
export LATENV="LATTICE=square LX=8 LY=8" RUNDIR=/N/slate/$USER/PP-NQS/square-projected/square_8x8/c8l4/dyn_cut1e-6_w8 TAG=square_8x8_cut1e-6_w8_a8
PROBE=1 ./submit_pp_qmc.sh
```
Then the full run, with the sample count chosen from the probe's time per step (`$RUNDIR/logs/qmc_*.out`):
```bash
T_MAX=0.4 MEM=128G N_CHUNKS=4 N_SAMPLES=2000 ./submit_pp_qmc.sh
```
Bring back `$RUNDIR/qmc_results/*.csv` and the logs.

(The 6×6 bilayer PP-QMC probe, 8976437/8976438 failed on missing `qmc/`, 8976633 ran with the old kernel, is not
needed any more.)

### P2. 6×6 J1–J2 J2 = 0.5, w10 1e-6 beyond t = 0.35 by split propagation (Quartz) — 2026-11-13
The 6×6 w10 operator stopped at t = 0.35 (memory cap). W(t) is linear, so the saved W(0.30) is split into 3 parts
(by string hash), each evolved on its own 480 GB node to t = 0.5 (stops earlier if a part passes MAX_TERMS), and the
contraction adds the parts with the same samples (pp_nqs_fused.jl finds W_<label>_p<i>of3_t<step>.bin). Restarting from
t = 0.30 (not 0.35) gives a free check: the summed parts at t = 0.35 against the saved full operator.
4×4 test: split vs merged identical (|Δ| = 0 at 12 digits) with the weight cap alone; with a 1e-5 cutoff the per-part
cutoff changes C by the same order as the cutoff itself (0.010 vs 0.005 at t = 0.2, 0.017 vs 0.021 at t = 0.3).
Parts go to `Wsplit/` (not `W/`), so the still-queued 6×6 w10 ztz tasks do not pick them up. Needs on Quartz:
`cluster/pp_propagate_save.jl`, `cluster/pp_nqs_fused.jl`, `cluster/pauli_w_io.jl` (new), `cluster/w_norm.jl`.

## Prerequisites for C2

### T1. Training, J1–J2 8×8, J2 = 0.45 and 0.55, Big Red
Warm start from the J2 = 0.5 spin-parity state, which is snapshotted at submit time. References: Nomura & Imada 2021,
Table 1. Copy the updated `submit_j1j2_projected_large.sh` (2026-11-12, `eref` for 0.45 and 0.55) first.
```bash
export INIT_FROM=/N/slate/$USER/PP-NQS/j1j2-projected/8x8_J20.5/c8l4_pp_sp/rbm_j1j2_8x8_J2_0.5_proj_a8_l4
SIZES=8 J2S="0.45 0.55" PP=1 SPIN_PARITY=1 RUN_TAG=pp_sp SEGMENTS=4 TRAIN_TIME=48:00:00 ./submit_j1j2_projected_large.sh
unset INIT_FROM
```

### P1. Propagation, J1–J2 8×8, J2 = 0.45 and 0.55, w10 to t = 0.35, Quartz (4 × 480 GB, ≤ 96 h)
If Quartz is full, run 0.55 first (it is inside the spin-liquid window).
```bash
STAGE=prop REUSE_W=0 RUN_TAG=pp_sp J2S="0.45 0.55" RUNS="8:1e-6:10:0.35" ./submit_j1j2_projected_dynamics.sh
```

## Decide later
- **J1–J2 8×8, J2 = 0.5, resume training:** decide once its `check.txt` is in (about +1.7–2 % vs Nomura & Imada
  −1.995544 Pauli). If it is resumed, the queued contractions (w8, and C1) still wait for the old check job, so hold
  them first (`scontrol hold <id>`).
- **J1–J2 6×6, J2 = 0.5:** copy the results again when every w10 task has finished. There is nothing to run.

## Submitted
(move items here with their job IDs)

**2026-11-12, J1–J2 8×8 J2 = 0.5** (neither state was finished: `c8l4_pp` 1437/3000 its, +2.34 %, its segment 2 (8911203)
died silently on node nid0531; `c8l4_pp_sp` 702/3000, +1.97 %):
- `c8l4_pp` resume, Big Red: 8999937, 8999938 (2 × 24 h, ≈ 60 it/h → done ≈ 14 Nov), check 8999939.
  w10 contraction (t ≤ 0.35): 9000068 / 9000069 (afterok:8999939), post 9000070.
- `c8l4_pp_sp` resume, Big Red: 8999940 (afterany:8962885, the old segment) … 8999943 (4 × 48 h, ≈ 15 it/h → ≈ 19 Nov),
  check 8999944. Its contractions are **held**: w8 8990420 / 8990421 / post 8990422; w10 8990800 / 8990801 (renamed
  `pcsp_*` so they do not block the `c8l4_pp` submission) / post 8990802. Release with
  `scontrol release 8990420 8990421 8990422 8990800 8990801 8990802` once `c8l4_pp_sp/*.done` exists.
- T1 (J2 = 0.45 / 0.55 training, Big Red): 8991635–8991639 / 8991640–8991644. P1 (w10 propagation, Quartz): 12812615–12812618.
  J2 = 0.45 at +4.9 %, ⟨S²⟩ 0.68 after segment 1: restart from scratch (new RUN_TAG, no INIT_FROM) if still > 2 % on 14 Nov.
- W(t) for 8×8 J2 = 0.5 w10 is complete to t = 0.4 (2.1 × 10⁹ strings); scratch purge ≈ 10 Dec.

**2026-11-14, Big Red:**
- 8×8 J2 = 0.5, persistent chains (`PERSIST_CHAINS=1 PERSIST_BURN0=3000`), warm start from the `c8l4_pp_sp1114` snapshot
  (which failed its long-chain check: +14 %, ⟨S²⟩ 2.1), folder `c8l4_pp_sp_pc`: train 9033412 → 9033413 (2 × 48 h),
  check 9033414. Then a long-chain check (64 chains, 3000 sweeps) by hand; contraction only if it passes.
- Snapshot `c8l4_pp_sp1114` check 9031719 (failed), short-chain check 9032917; J2 = 0.45 snapshot check 9032918 → C2.
- PP-QMC square 8×8 full run 9032119/20 → 9032121 (done); norm sweep 9032095–9032115 (done, TMAX 0.30).

**2026-11-14 (evening), Big Red — extra contraction tasks for the noisy 8×8 points (t ≤ 0.3, 500 samples per task):**
- Shastry–Sutherland 8×8, J′ = 0.63 / 0.72 / 0.80, tasks 17–64 per channel (from `~/NQS-PP-pkg-1110/cluster`);
  0.80: ztz 9036355, post 9036356 (0.63 / 0.72 IDs printed just before).
- J1–J2 8×8 J2 = 0.2, tasks 73–136: xtx 9036360, ztz 9036361, post 9036362.
- Pending jobs excluded from nid0150 (Bus errors). Copy back only `nqs_corr_*_t1_s*.csv`, then rerun protocol_bands.py
  (ss_8_*, j1j2_02_8) and fss/fss_ss.py.

**2026-11-14 (night), Big Red — 8×8 J1–J2 J2 = 0.5 contraction on the 12 Nov state `c8l4_pp_sp1112`** (spin parity on;
long-chain check WITH spin parity on the Mac: +1.90 % vs Hu et al. 2013, ⟨S²⟩ 0.12, robust agree; the cluster check
script is outdated and ignores spin parity — replaced 14 Nov). w10 1e-6, t ≤ 0.3, 24 × 500 samples per channel:
xtx 9038673, ztz 9038674, post 9038675. pp_nqs_fused.jl + deps updated on Big Red before submission (spin parity).

**2026-11-15, 8×8 J1–J2 J2 = 0.5 to t = 0.50 (w10, 1e-6), user request** (4×4 exact test: rank 2 on NQS data improves from
0.12 J error at t ≤ 0.25 to 0.03 J at t ≤ 0.40):
- Stage 1 (Quartz; 2026-11-16 22:30: xtx 12907078–82 running 19–26 h, ztz 12907083–88 running 1–17 h, 1 of 12 `_t10` files written; job 12907077 presumably the finished part): split propagation from W(t = 0.40) (step 8), NPARTS = 6, 2 channels → 12 jobs
  `pps_{xtx,ztz}_8x8_05_p1..6` (480G, 96 h), parts written into the same scratch `W/` as `W_<label>_p<i>of6_t{9,10}.bin`.
- Stage 2 (Big Red, only when 12 files `W_*_p*of6_t10.bin` exist): new tasks 101–220 × 100 samples to t = 0.5:
  `DISCARD_BAD_CHAINS=1 FORCE_SUBMIT=1 ARRAY=101-220 N_SAMPLES=100 TASK_TIME=48:00:00 CHUNK_MEM=200G STAGE=contract J2S=0.5 RUN_TAG=pp_sp1112gf RUNS="8:1e-6:10:0.5"`
  (updated 2026-11-16: filtered folder `c8l4_pp_sp1112gf`, 200G after the 128G OOM on xtx 25–72).
  Reminder set (macOS, 15 Nov 15:48). Scratch purge ≈ 10 Dec.

**2026-11-16, Big Red — 8×8 J1–J2 J2 = 0.5 and 0.45 contraction with bad-region chains discarded** (`DISCARD_BAD_CHAINS=1`,
margin 0.5 per site above the median chain). States copied from the Mac (md5 verified on Big Red): J2 = 0.5 →
`8x8_J20.5/c8l4_pp_sp1112gf` (12 Nov state, spin parity 1); J2 = 0.45 → `8x8_J20.45/c8l4_pp_sp1114gf` (14 Nov snapshot,
no spin parity). W linked from scratch. w10 1e-6, t ≤ 0.3, 24 × 500 samples per channel. Job IDs (Big Red squeue 2026-11-16 ~23:00, all PD on Priority): CANCELLED and resubmitted 2026-11-16 ~23:30 with resubmit_missing.sh (only tasks not reaching t = 0.30): J2 = 0.5 xtx 9069822_[1-24] (post 9069823), ztz 9069824_[1-4,17,22-24] (post 9069825); J2 = 0.45 xtx 9069826_[2,9-24] (post 9069827), ztz 9069828_[1,4,9,11,12,17-24] (post 9069829); all held by ReqNodeNotAvail (nid0001-0638, Big Red down). SECOND COPY on Quartz (2026-11-17, task ids +100, own seeds/files in the same results folders; use whichever finishes first, cancel the rest): J2 = 0.5 xtx 12942990_[101-124] (post 12942991), ztz 12942992_[101-104,117,122-124] (post 12942993); J2 = 0.45 xtx 12943001_[102,109-124] (post 12943002), ztz 12943003_[101,104,109,111,112,117-124] (post 12943004); PP-QMC square 8×8 t ≤ 0.40, 500 samples/chunk: xtx 12943005_[103-140], ztz 12943006_[102-140] (post 12943007); DMRG 8×8 OUTDIR=dmrg_8x8_quartz: COMPLETE in the first job (12942972, 3.9 h; D = 2000 +0.465 % vs Sandvik 1997, trunc 1.35e-4); 73/74 cancelled; MPS timing 12952865 (no dependency). Big Red DMRG 9067634–36 now redundant. Split propagation 2026-11-17: xtx 6/6 parts at t = 0.50, ztz 1/6 (all 6 past t = 0.45). Stage 2 plan: tasks 301–420 (not 101–220: 101–124 are the t ≤ 0.30 Quartz copies in the same folder), N_SAMPLES=200, 480G, 96 h, xtx first, ztz when its 6 _t10 parts exist. Old: contraction arrays J2 = 0.5: 9064552 (xtx)/9064553 (ztz), post 9064554 (confirmed: tasks 1–24 each have their own JobId, i.e. they started and were requeued); J2 = 0.45: 9064563/9064564, post 9064565. 41 (0.5) and 35 (0.45) task CSVs already on disk, last written 19:33 — tasks probably requeued after the Slurm outage. Also queued: PP-QMC square 9068701/9068702 (post 9068703), DMRG 8×8 9067634–36, older 9060128_25/9060129, 9050941–43, 9038675, 9036342, 10×10 8962889–94.
These supersede the unfiltered c8l4_pp_sp1112 / c8l4_pp_sp contractions for the paper.

## Remaining for the paper (user, 2026-11-17 night) -- only these three
1. **Square Heisenberg 10x10 and 16x16, better results.** 10x10 now: alpha = 8 singlet state +0.062 %, 6000 samples, X unresolved
   (2.69(14) -> 2.48(11) J for t <= 0.25 ... 0.40), M 0.078(9) J; missing: norm of the 10x10 operator beyond t = 0.30, more samples.
   12x12 skipped (user: adds nothing). 16x16 is RUNNING in the co-worker's account (user, 2026-11-17); we only analyse what comes back. Plan in RUN_SINGLET.md (SIZES="10 12 16": 16x16 64 cores, 220 GB, <= 96 h
   per stage); 256 sites needs the >128-qubit Pauli strings (PauliOperators BitIntegers branch) for propagation.
2. **PP-QMC vs PP-NQS 8x8, more samples.** At t <= 0.30 (bands_compare.csv, tJ = 1.2): zone boundary agrees; differences at
   (0,pi/4) 1.252(25) vs 1.440(40), (pi/4,pi/4) 1.676(34) vs 1.847(38), (3pi/4,3pi/4) 1.378(4) vs 1.318(11), M 0.163(3) vs 0.178(1);
   S(M) 15.51 vs 15.18 (+2.2 %). QMC errors (0.04 J) are 2-4x the NQS ones, so more QMC samples first: arrays 12943005/12943006
   (t <= 0.40, chunks 105-140, 500 samples each) pending; 4 chunks per channel at t = 0.40 so far.
3. **8x8 J1-J2, J2 = 0.5: longer window + more samples to resolve X and M.** gf contractions (t <= 0.30; 0.5 xtx 10/24, ztz 21/24) and
   stage-2 t <= 0.50 (xtx 12952967_[301-420], 301 running; ztz needs split parts 2-6, stuck at t = 0.45 in 12907084-88 for > 1 day).
   Norm: 98.5 % at t = 0.35, 95.9 % at 0.40 -> t = 0.50 is a test beyond the 98 % rule.

## Handed off (10×10 package, not run by us)
All 10×10 runs: bilayer, J1–J2 0.2/0.5, Shastry–Sutherland 0.63/0.72/0.80 (training, propagation, contraction,
exact dimer, PP-QMC). See `NQS-PP-10x10-package-2026-11-12/README.md`.

### Status 2026-11-17 evening (Quartz)
- PP-MPS 8x8 (D = 2000): timing 12952865 and full accuracy run 12958149_[1-16] (MODE=full, 16 x 64 samples, t <= 0.30) both PENDING (Priority).
- J1-J2 8x8 t <= 0.30 contractions complete: J2 = 0.5 xtx 8/24, ztz 20/24; J2 = 0.45 xtx 9/24, ztz 14/24 (running: 12942990_108-110, 12943001_110, 12942992_104).
- Norm sweep (wnorm_t040.csv), retained norm x / z: J2 = 0.5: 0.9957 (t=0.30), 0.9853 (0.35), 0.9594 (0.40); J2 = 0.45: 0.9968 (0.30), 0.9888 (0.35).
  -> longest window passing the 98 % rule: t <= 0.35 for both couplings; t <= 0.40 fails (95.9 %).
- Stage-2 contraction 12952967_[301-420] (xtx, to t = 0.50) still PENDING: KEEP (user, 2026-11-17): test whether t <= 0.50 resolves X and M; reported as a test beyond the 98 % norm rule, next to the t <= 0.35 production window.
- Split propagation ztz t = 0.50: 1/6 parts; KEEP running (pps_ztz 12907084-88): the ztz half of the t <= 0.50 test needs all 6 parts.
- PP-QMC square 8x8 t <= 0.40: 4 chunks per channel (pending 105-140).
- PP-MPS 8x8 timing 12952865 (D = 2000, log logs/mpspp_timing_12952865_1.out): core-s per sample, both channels, 2 % of groups timed:
  t=0.05 5.1e3, 0.10 3.2e4, 0.15 1.24e5, 0.20 3.37e5 (93 core-h); 1.5-1.65 core-s per string group, so ~360 core-h/sample at t=0.30,
  ~900 at 0.40; 2-3e4 x PP-NQS. Transcribed to PP-NQS-cluster-results/incoming_20261117/dmrg_8x8_quartz/contract/mps_timing_12952865.csv;
  in fig_cost_8x8 (b) and the appendix. t = 0.25 added 2026-11-18 (6.325e5 core-s, 1.56 core-s/group, 2.3e4 x NQS; text now 650 core-h to t = 0.30). t = 0.30 still to come (add row). Full run 12958149 (16 x 64 samples to
  t = 0.30, ~44 000 core-h per task) cannot finish: recommended scancel (user's call).

**2026-11-18 ~02:00 — 8×8 J1–J2 J2 = 0.5 stage 2 (t ≤ 0.50) also on Big Red** (Big Red back up; same W(t) on shared slate/scratch;
pp_nqs_fused.jl + pauli_w_io.jl md5-identical to Quartz): xtx 9076391_[501-580], ztz 9076392_[501-580], post 9076393;
N_SAMPLES=100, CHUNK_MEM=240G, 48 h. Quartz stage-2 task 12952967_301 uses 187 GiB at ~4 h (sstat), so 240G may or may not hold
at t = 0.50. USER RULE: nothing on Big Red is cancelled from now on. If Big Red tasks pass t = 0.50 → scancel pending Quartz
12952967 tasks; if they OOM → Quartz carries stage 2. ztz needs all 6 `_p<i>of6_t10` parts (part 6 = Quartz 12907088, still
running): w_part_files errors on an incomplete set, so an early ztz task stops at t = 0.50 after saving t ≤ 0.45 (resume skips done t).
Big Red DMRG 9067634 cancelled (done on Quartz).

**2026-11-18 02:20 — extra 8×8 J2 = 0.5 samples, tiered by t (memory ∝ largest step)** — all in `c8l4_pp_sp1112gf`, 500 samples/task
unless noted. Big Red: t ≤ 0.20 801-960 (60G), t ≤ 0.25 761-800,961-1000 (120G), t ≤ 0.30 601-760 (200G; t ≤ 0.30 task measured
192 GB MaxRSS, 9069822_1) — acceptance not confirmed; t ≤ 0.40 125-204 (240G) and t ≤ 0.50 205-284 (100 samples, 240G) REJECTED by
QOSMaxSubmitJobPerUserLimit → resubmit when room (reminder 10:23). Quartz: t ≤ 0.40 421-500 (480G) and t ≤ 0.50 ztz-only 301-420
(200 samples, 480G) not yet submitted (wrong directory). Array IDs must be ≤ 1000 (1101+ rejected). IDs with results so far: 1-24,
101-124 (partial), 301-302.

**2026-11-18 09:20 — Big Red squeue check (tiers):** ACCEPTED t ≤ 0.20 xtx 9076516_[801-960], ztz 9076517_[801-960], post 9076518;
t ≤ 0.30 xtx 9076519_[601-760], ztz 9076520_[601-760], post 9076521. t ≤ 0.25 (761-800,961-1000) NOT in queue → rejected (QOS);
moved to Quartz together with t ≤ 0.40 421-500 and ztz t ≤ 0.50 301-420. Big Red holds ≈ 950 tasks (144 R + ≈ 800 PD), so Big Red
t ≤ 0.40 125-204 / t ≤ 0.50 205-284 still wait for room. Stage 2: 9076391_501-502 and 9076392_501 running.

**2026-11-18 ~09:50 — Quartz:** MPS accuracy run 12958149 cancelled by user (infeasible, 685 core-h/sample to t = 0.30). Timing job 12952865 COMPLETED (t = 0.30: 1.33e6 core-s/sample).

**2026-11-18 — TDVP-NQS 8×8 (appendix "PP-NQS versus a fully variational treatment", fig_tdvp_8x8):** seed 1 of both drivers done
(Quartz 12935722 tdvp, 12935723 schmitt; analysis paper/tdvp_8x8_quartz/tdvp_vs_pp.py). TO RUN: seeds 2 and 3, both drivers
(4 jobs, ~30 h each, 64 cores, 200G) for the TDVP run-to-run error bar — first copy the updated benchmarks/cluster_tdvp_8x8/tdvp_corr.py
(output name now carries _s<seed> for seed ≠ 1; the old one would overwrite seed 1). Optional: DRIVERS=schmitt NSAMPLES=16384
TIME=96:00:00 (is the TDVP error sampling-limited?). W(t) propagation cost for the text: 1405 s/channel to t = 0.30 (heis8-singlet
cutoff logs, prop column) — no run needed.

**2026-11-18 ~11:20 — 8×8 J2 = 0.45 extra samples CANCELLED on Big Red (user's explicit call, exception to the no-cancel rule):**
pc_xtx (9069826, 17 running) and pc_ztz (9069828, 13 running) of j1j2-projected/8x8_J20.45/c8l4_pp_sp1114gf/dyn_cut1e-6_w10, plus
their post jobs. Completed time steps stay in the per-task CSVs. RESUBMIT around 2026-11-22 (reminder c6d14bca, session-only): new IDs
not overlapping the used ones, tiered by t as for J2 = 0.5, J2S=0.45 RUN_TAG=pp_sp1114gf.

**2026-11-18 ~11:30 — Big Red:** J2 = 0.5 t ≤ 0.25 (120G, 16 h, 500 samples) submitted: xtx 9080400_[761-785], ztz 9080401_[761-785], post 9080402. J2 = 0.45 arrays 9069826/9069828 + posts 9069827/9069829 cancelled (CG). Old CG 9036342, 9038675, 9067634 stuck in completing since morning (nodes nid0479/0480/0408; admin issue). Still to submit: 0.25 786-800,961-1000; 0.40 125-204; 0.50 205-284 (Big Red); Quartz 421-500 (0.40) and ztz 301-420 (0.50).
**2026-11-18 ~11:40 — Big Red:** J2 = 0.5 t ≤ 0.25 more: xtx 9080563_[786-800], ztz 9080564_[786-800], post 9080565. Left for t ≤ 0.25: 961-1000.

**Paper priority list (2026-11-18):** 1. 8×8 J2 = 0.5 X/M (t ≤ 0.50, ≥ 100k samples). 2. PP-QMC vs PP-NQS 8×8 more QMC samples. 3. Square 10×10 + 16×16. 4. TDVP-NQS vs PP-NQS 8×8 (appendix + fig_tdvp_8x8 done): run seeds 2 and 3 of both drivers on Quartz for the TDVP error bar, then update the figure and remove the \tov.

**2026-11-18 ~12:30 — analysis of incoming_20261118:**
- 8×8 J2 = 0.5: unfiltered sp1112 (24 xtx / 23 ztz to t = 0.30) and filtered sp1112gf (19 / 25) agree (rms z 0.5–1.1) → pooled
  (protocol_bands/run_j1j2_05_8_pooled.py, out/j1j2_05_8p_*). t ≤ 0.30: X 1.28(9) (was 1.38(7)), (π,3π/4) 0.568(40), M bimodal
  (central 0.25, bootstrap median 0.46, IQR 0.27–0.76; 65 % of replicas < 0.6) — M NOT resolved; needs t ≥ 0.35–0.40 data.
  Stage-2 tasks (Quartz 301–303) have reached t = 0.30 only.
- PP-QMC vs PP-NQS 8×8 to t ≤ 0.40 (heisenberg_sizes/ppqmc8_t040.py; QMC 39.5k xtx / 29.5k ztz reaching 0.40): lines with S ≥ 0.5
  agree within median 0.05 J, max 0.10 J at t ≤ 0.40 (0.22 J at t ≤ 0.30 with the same tasks); rms z 1.64; M 0.16 vs 0.16.
- 10×10 J2 = 0.5 training (Big Red): c8l4_pp it 2474 E/N −0.49643 (S·S, training est.) = +0.24 % vs Nomura–Imada −0.497629,
  ⟨S²⟩ 0.01; c8l4_pp_sp it 1706 +0.40 %; c8l4 (no pp) +1.97 %, ⟨S²⟩ 0.25. Independent check pending.

**2026-11-18 ~13:00 — user: PP-QMC is appendix-only, no more cluster time for it; priority now 10×10 J1–J2 J2 = 0.5 contractions.** Plan: propagate W(t) on Quartz now (state-independent): RUN_TAG=pp J2S=0.5 RUNS="10:2e-6:10:0.4" PROP_MEM=480G PROP_TIME=96:00:00 STAGE=prop (w10 for J2 ≥ 0.45; 2e-6 so the 480 GB node reaches t ≈ 0.35; maxterms 1.36e9). Contract the c8l4_pp state (+0.24 % training) once it is .done and its check passes; t ≤ 0.25 tier on Big Red, t ≤ 0.30/0.35 on Quartz. Cancel pending Quartz PP-QMC (12943005/06, post 12943007); Big Red PP-QMC 9068701/02 left running (no-cancel rule).

**2026-11-18 ~14:00 — 10×10 J1–J2 J2 = 0.5 dynamics, state c8l4_pp1118 (snapshot of c8l4_pp at it 2474, local check 4k samples
+0.223 %, ⟨S²⟩ 0.03; 100k check running locally), 2e-6 + w10, small-memory plan on BOTH clusters (shared /N/slate, /N/scratch):**
- A: STAGE="prop contract" RUNS="10:2e-6:10:0.2" PROP_MEM=64G + tier-1 contraction t ≤ 0.20 (32 CPUs, 48G, 250 samples/task):
  Big Red ARRAY=1-15, Quartz ARRAY=201-240. Duplicate propagation on both; when one writes DONE, cancel the Quartz one (Quartz only).
- B: split W(0.20) (START_STEP=4) into 16 parts per channel → t = 0.30, 64G each (pps_*_10x10_05_p*of16).
- C: tier-2 contraction t ≤ 0.30 after all 32 part files exist: Big Red ARRAY=101-180, Quartz ARRAY=301-380, 125 samples, 64G, 32 CPUs.

**2026-11-18 — 10×10 J2 = 0.5 c8l4_pp1118 independent check (Mac, 100k samples, S² on 20k, seed 11): E/N −1.985731(77) Pauli = +0.240 % vs Nomura–Imada (robust +0.241/+0.243 %), var/N 0.060, ⟨S²⟩ 0.0185(22). PASSES (ΔE < 1 %, ⟨S²⟩ < 0.05).** File: incoming_20261118/states_10x10/c8l4_pp1118/check_local_100k.txt
**2026-11-18 ~14:30 — Big Red 10×10 Step A:** prop xtx 9081004 (64G, to t = 0.20) submitted; its contraction array 1-15 REJECTED (QOSMaxSubmitJobPerUserLimit) and the script stopped before ztz. Next: ztz prop alone on Big Red; full Step A on Quartz (ARRAY=201-240).
**Big Red 10×10 props:** xtx 9081004, ztz 9081112 (64G, t ≤ 0.20). 10×10 training jobs 8962889/8962893 cancelled by user (dead after Slurm I/O error) → checks jc_10 8962890/8962894 now pending.
**Big Red 10×10 t ≤ 0.20 contraction:** xtx 9081143_[1-40] (after 9081004), 250 samples, 32 CPUs 48G; ztz array REJECTED (job limit, CG still counted) → resubmit OBSERVABLES=ztz ARRAY=1-40 when room.
**10×10 bundle for other machines/clusters:** ~/arnab/workspace/PP-Dynamics/NQS-PP-results/j1j2-10x10-J20.5/bundle_10x10_pp1118.zip (package, state c8l4_pp1118, W(t ≤ 0.20) both channels, run_machine2.sh, submit_cluster.sh). Task-id ranges: Mac 9001–9499, second machine 9501–19999, outside cluster 20001+.

**2026-11-18 — bilayer 10×10×2 (user: priority, ~4 days later = ~22 Nov):** current 16 tasks × 500 per channel (t ≤ 0.30) give
k_z = π band converging to QMC (median Δ +0.108 → +0.029 J from 8×8 to 10×10; Goldstone 0.078 → 0.043 J, ≈ 1/N) but errors
0.10–0.16 J median, up to 1 J near Γ (S < 0.35). Plan: +32 tasks × 500 (or 64 × 250 on 32 CPUs) per channel → ~24k samples,
~24k core-h (5450 core-s/sample to t ≤ 0.30). Check W(t) still on scratch first (propagated Nov 9–13; purge after ~30 days).
Analysis: figure_scripts/bilayer_analysis/bilayer_fss_8_10.py. Reminder 18850c66 (session-only).

**2026-11-18 ~18:00 — 8×8 J1–J2 J2 = 0.3 (user: compare with literature, Ferrari–Becca VMC 22×22 at J2 = 0.3, digitized):** Big Red training warm-started from 8x8 J2 = 0.2 (INIT_SYM=.../8x8_J20.2/c8l4/rbm_j1j2_8x8_J2_0.2_proj_a8_l4.sym SIZES=8 J2S=0.3 ITERS=1500), prop STAGE=prop J2S=0.3 RUNS="8:1e-6:8:0.3" PROP_MEM=128G; contraction after the check: ARRAY=1-40 N_SAMPLES=500 CHUNK_CPUS=32 CHUNK_MEM=64G (20k/channel, ~800 core-h). Job IDs: pending.
**2026-11-18 evening — Quartz queue:** 8×8 J2 = 0.3: training jp_8_0.3 12971141 (+segment 12971142), check jc_8_0.3 12971143, prop xtx 12971250 / ztz 12971251 (to t = 0.40). 10×10 J2 = 0.5 Step A props pp_xtx/ztz 12967607/12967608 (Quartz). Norm job wnorm_all 12968101. Contraction tiers for J2 = 0.3 (t ≤ 0.30: 1-40 × 500, 64G; t ≤ 0.40: 101-120 × 250, 240G) to be submitted with automatic afterok:check + afterany:prop dependencies.
**8×8 J2 = 0.3 contraction (Quartz), locked on afterany:prop + afterok:check 12971143:** t ≤ 0.30 tier xtx 12971492_[1-40], ztz 12971493_[1-40] (500 samples, 32 CPUs, 64G), post 12971494; t ≤ 0.40 tier (manual sbatch, names pc4_*) xtx 12971515_[101-120], ztz 12971516_[101-120] (500 samples, 64 CPUs, 240G, 40 h). Results: j1j2-projected/8x8_J20.3/c8l4/dyn_cut1e-6_w8/results. Reference: Ferrari–Becca VMC J2 = 0.3 (22×22, digitized).

**2026-11-18 ~18:45 — user: all 8×8 J2 = 0.5 on Big Red, all 10×10 on Quartz.** Quartz: scancel 12952967_[310-420] (pending 8×8 stage-2 xtx; running 303–309 finish) and duplicate 10×10 props 12967607/08 (Big Red 9081004 xtx done, 9081112 ztz running; shared scratch). New on Quartz: 10×10 t ≤ 0.20 contraction xtx IDs 201-240 (ztz after DONE_ztz), split to t = 0.40 16 parts × 64G (xtx now, ztz after DONE_ztz), later t ≤ 0.30/0.40 tiers. Big Red 10×10 xtx 9081143 left to run (no-cancel rule). 8×8 J2 = 0.3 chain stays on Quartz unless user moves it.
**Quartz 10×10 J2 = 0.5 (pp1118):** t ≤ 0.20 xtx contraction 12971558_[201-240] (post 12971559); split to t = 0.40 xtx parts 12971560–12971575 (16 × 64G). Duplicate props 12967607/08 cancelled. Norm job 12968101 running. Pending: ztz contraction + ztz split after Big Red 9081112 writes DONE_ztz; scancel 12952967_[310-420] not yet done.
**Quartz 10×10 ztz:** waiter wait_ztz10 (polls DONE_ztz from Big Red 9081112), split ztz parts 12971589–12971604 (afterok:waiter), ztz t ≤ 0.20 contraction 201-240 (afterok:waiter; ID pending).

**2026-11-18 ~23:10 — 8×8 TDVP vs PP-NQS, like-for-like (user):** same ground state (OUR 8×8 PP-NQS state
`heis8-singlet/train/8x8/rbm_8x8_alpha8_c_s2_sym.bin`, ported to NetKet: `benchmarks/cluster_tdvp_8x8/ours_rbm.py`, export
`ours/ours_8x8.txt`; log ψ = PauliNQS to 1e-13, E/N −2.6901(5) vs −2.68959(26)), same step δt = 0.05 (PP Trotter step; TDVP RK4),
same samples 3 × 4096, zz only, t ≤ 0.40. Local smoke test (512 samples, one δt = 0.05 step) ran end to end but E/N of the evolving
state jumped −2.581 → −2.379 in one step (δt = 0.005 runs drifted 0.1–0.24 % over 60 steps): watch the energy drift.
- Copy `benchmarks/cluster_tdvp_8x8/` (tdvp_corr.py, ours_rbm.py, ours/ours_8x8.txt, submit_tdvp.sh) to Quartz.
- TDVP: `OURS_STATE=<abs>/ours/ours_8x8.txt DT=0.05 T_MAX=0.4 SEEDS="1 2 3" TIME=24:00:00 ACCOUNT=r01859 PART=general ./submit_tdvp.sh` (both drivers).
- PP-NQS: `BASE_DIR=/N/slate/$USER/PP-NQS/benchmarks/tdvp_8x8_ppnqs RBM=/N/slate/abachhar/PP-NQS/heis8-singlet/train/8x8/rbm_8x8_alpha8_c_s2_sym.bin ALPHA=8 COMPLEX=1 TRUNCS="1e-6:8" OBSERVABLES=ztz N_SAMPLES=4096 SAMPLE_N_CHUNKS=3 T_MAX=0.4 ACCOUNT=r01859 PART=general ./submit_heis8_cutoff_sens.sh` (DRY_RUN_SUBMIT=1 first).
**2026-11-18 ~23:30 — UPDATE (user): TDVP does not tolerate δt = 0.05 → paper uses TDVP at δt = 0.005, and says so.** 4×4 J2 = 0,
same cached ground state, exact sums: δt = 0.05 → fidelity 0.99999 → 0.159 after ONE step (E/N −2.339 → −2.000); 2000 samples →
F 0.040 at t = 0.05, 0.001 at t = 0.1; δt = 0.005 → F 0.971 at t = 0.4, energy conserved to 5e-4. δt scan 0.01/0.02/0.025 running.
8×8 Quartz plan (replaces the δt = 0.05 line above):
- TDVP from our state, paper runs: `OURS_STATE=<abs>/ours/ours_8x8.txt DT=0.005 T_MAX=0.4 SEEDS="1 2 3" TIME=48:00:00 ACCOUNT=r01859 PART=general ./submit_tdvp.sh` (both drivers; ~80 RK4 steps, ~16 h each at 730 s/step).
- 8×8 stability check: same with `DT=0.05 SEEDS="1" TIME=12:00:00` (8 steps; expect the energy to jump).
- PP-NQS unchanged (3 × 4096, zz, t ≤ 0.4, δt = 0.05 Trotter); the Trotter error enters as a band measured on 4×4.
**2026-11-18 ~23:40 — UPDATE (user): no new 8×8 PP-NQS run.** Use the existing PP-NQS 8×8 run on the same state (δt = 0.05,
1e-6 + w8, t ≤ 0.4, 19 chunks × 10k samples, `PP-Dynamics/NQS/heisenberg_sizes/s2_test/L8w8_t0.4_c*`); matched samples = 3 chunks
or errors rescaled to 3 × 4096. Each method at its own converged step: PP δt = 0.05 with the Trotter error measured on 4×4 (band);
TDVP δt = 0.005 (its step error measured on 4×4 via δt = 0.0025). Standalone TDVP package for an outside runner:
`benchmarks/pkg_tdvp_vs_ppnqs_8x8/` (README, submit_tdvp.sh, smoke_test.sh; PP-NQS part optional).

**2026-11-19 — 10×10 J1–J2 J2 = 0.5 (pp1118) big tier to t = 0.40 (user: 50k xx + 40k zz), Quartz.** Status before: xx 250 / zz 350
samples to t = 0.30 (Mac 9101–9103 + second machine 9501–9504), xx 10k to t ≤ 0.20 (Quartz 201–240 done; Big Red 9081143 1–7
TIMEOUT at 12 h vs 40–76 min normal = hang, 8/10/11/14 done). xx split 12971560–75: all 16 parts at t = 0.40 (31–48 M strings each).
zz: Big Red prop 9081112 pending (est. start 11-19 11:28) → Quartz waiter 12971584 → zz split 12971589–604 (to 0.40).
Cost from machine-2 timings (t = 0.35 extrapolated): xx ≈ 12k thread-s/sample + ~2 h grouping/task, zz ≈ 1.7k thread-s/sample.
- xx: `STAGE=contract J2S=0.5 RUN_TAG=pp1118 RUNS="10:2e-6:10:0.4" OBSERVABLES=xtx ARRAY=401-600%40 N_SAMPLES=250 CHUNK_CPUS=32
  CHUNK_MEM=96G TASK_TIME=48:00:00` (200 × 250 = 50k; ~28 h/task; ~180k core-h). Job ID: pending.
- zz (after DONE_ztz exists): same with `OBSERVABLES=ztz EXTRA_DEP=afterok:<12971589…604 if still queued> ARRAY=401-500%40
  N_SAMPLES=400 TASK_TIME=24:00:00` (100 × 400 = 40k; ~8 h/task; ~26k core-h). Job ID: pending.
- Check the first finished tasks' timing_*.csv (rss, contract_s at t = 0.35/0.40) and raise/lower the throttle (scontrol update JobId=<id> ArrayTaskThrottle=N).

**2026-11-19 — user: cancel all 8×8 J2 = 0.5 work on Big Red, move the capacity to 10×10; KEEP 8×8 J2 = 0.3 (Quartz chain).**
Command given: `scancel 9076391 9076392 9076516 9076517 9076519 9076520 9080400 9080401 9080563 9080564` (stage 2 t ≤ 0.50 and the
t ≤ 0.20/0.25/0.30 tiers); posts 9076393/9076518/9076521/9080402/9080565 kept (afterany → combine what exists). Reason besides
priority: Big Red tier tasks hang (same work 1–4.5 h COMPLETED vs TIMEOUT at 16 h / 24 h; 10×10 9081143 same pattern, Quartz never).
8×8 J2 = 0.5 samples on the Mac (copies of 18 Nov): xx 20.6k / zz 23.9k to t = 0.30 (sp1112 12.0k/11.5k + sp1112gf 8.6k/12.4k),
54k / 49k to t = 0.25, none to 0.40/0.50; Big Red finished ≥ 9 more tier tasks since (not copied). Paper figure uses sp1112 only.
10×10 plan (user: 50k xx + 40k zz), tiered: xx 10k to t = 0.40 (ARRAY=401-440 × 250, 96G, 48 h) + 40k to t = 0.30
(RUNS="10:2e-6:10:0.3" ARRAY=301-380 × 500, 24 h); zz 40k to t = 0.40 (ARRAY=401-500 × 400, 24 h, after DONE_ztz / zz split). IDs pending.
**2026-11-19 (revised by user): 8×8 J2 = 0.5 — cancel only the short tiers, KEEP stage 2 (t ≤ 0.50, 9076391/9076392 + post 9076393).**
New command: `scancel 9076516 9076517 9076519 9076520 9080400 9080401 9080563 9080564` (t ≤ 0.20/0.25/0.30 tiers). Bring back all
finished CSVs of c8l4_pp_sp1112 and c8l4_pp_sp1112gf → incoming_20261119/j1j2-projected/8x8_J20.5/. If the earlier full scancel was
already run, stage 2 must be resubmitted (tasks not at t = 0.50).
**2026-11-19 afternoon — Big Red squeue:** 8×8 short-tier scancel took effect (9076516/17/19/20, 9080400/01/63/64 all CG); stage 2 kept:
9076391/9076392 tasks 501–520 R (up to 30 h), 521–580 PD; posts 9076393/9076518/9076521/9080402/9080565 PD (Dependency).
10×10 on Big Red: xx t ≤ 0.20 9081143 — 5, 6, 9 TIMEOUT at 12 h, 12/13 R 6 h, 16/18/19 R 2.5–3 h (Quartz 40–76 min) — SLOW, not hung (user: they wrote output; pp_nqs_fused.jl flushes every time step, so a TIMEOUT keeps all finished steps and resubmitting the same IDs resumes past them; compare timing_*_s<id>.csv contract_s with Quartz 201–240), 21–40 PD;
ztz 9085450_[1-40] (1–4 R) + post 9085451 → Big Red ztz prop 9081112 is no longer queued (check DONE_ztz → Quartz waiter 12971584);
xtx 9094761_[601-680] (601–603 R) + post 9094762 — parameters not logged (user-submitted). ≈ 50 jobs in CG (mostly the cancelled tiers; squeue TIME is run time, not time in CG): CG still counts toward the submit limit.
**2026-11-19 — 10×10 results folder check (Big Red):** xx files: 57 at t = 0.20, 3 at 0.15 (60 total). Big Red 9081143: 8, 10, 11, 14, 15, 17
at 0.20, 4 at 0.15; NO file at all for 1, 2, 3, 5, 6, 7, 9 (TIMEOUT 12 h) nor for running 12, 13, 16, 18, 19 (2.5–6 h). 9094761_602 at 0.20
after 2.6 h; 601 (2.9 h) no file. zz: no files (9085450_1–4 running 0.6–3.3 h). The CSV is opened right after sampling (≈ 7 s on the Mac),
so these tasks stall at start-up (loading/precompile/sampling), not in the contraction. Correction to the "SLOW, not hung" note above. Next: logs.
**2026-11-19 — 10×10 zz W(t) status:** Big Red prop 9081112 COMPLETED (14 min), DONE = 4, W t0–t4 present, retained norm 0.99969 at t = 0.20.
Quartz split (16 parts): t5, t6, t7 complete (16/16), t8 14/16 → zz contraction ready to t ≤ 0.35; t = 0.40 waits for 2 parts (w_part_files
errors on incomplete steps, so nothing is summed wrongly). Finished xtx CSVs (t = 0.20) to be copied to the Mac:
~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261119/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results/
**2026-11-19 evening — Quartz squeue:** 10×10 xx t ≤ 0.40 tier = 12984379_[401-600] (250 samples; 401–413 R 1–4.8 h, 414–600 PD) + post 12984380.
8×8 J2 = 0.3 chain blocked: training segment 12971142 PD (Priority) → check 12971143 → contractions 12971492/93, pc4 12971515/16, post 12971494 all waiting.
12984658_[205-244] pc_xtx_8* + post 12984659: not logged (user-submitted; ask). NO zz contraction on Quartz (201–240 zz and the 401–500 zz tier
were never submitted; slate results has 0 zz files); Big Red 9085450 zz writes nothing yet → cluster zz samples = 0.
**2026-11-19 — 10×10 J2 = 0.5 retained norm (sum of the 16 split parts; xx = zz):** t = 0.25 0.9983, 0.30 0.9944, 0.35 0.9850, 0.40 0.9651.
→ window rule (≥ 98 %): main window t ≤ 0.35; t = 0.40 FAILS (sensitivity only). zz part 15 was not missing (still running at the Big Red check);
restart 12991536 cancelled, DONE_p15 = 8 restored, all logs intact (16 parts at every t). Proposed: zz tier to 0.35 (ARRAY=401-500, 400 samples);
xx pending 12984379_[414-600] → resubmit to 0.35 (FORCE_SUBMIT=1) to skip the t = 0.40 step.
**2026-11-19 — Quartz 10×10 tiers:** xx 12984379_[401-413] running to t = 0.40 (pending 414–600 cancelled); xx to t = 0.35: 12991621_[414-600%40]
× 250 (96G, 24 h), post 12991622. zz: 12991396_[401-500%40] × 400 was already queued (submitted with RUNS …:0.4, i.e. to t = 0.40); the 0.35
resubmission was skipped as a duplicate.
**2026-11-19 — zz tier resubmitted to t = 0.35:** 12991396 (to 0.40, all pending) cancelled; ztz 12991648_[401-500%40] × 400 (96G, 24 h),
post 12991649. Quartz 10×10 now: xx 12984379_[401-413] (to 0.40) + 12991621_[414-600] (to 0.35); zz 12991648_[401-500] (to 0.35).
Expected at t ≤ 0.35: xx 13×250 + 187×250 = 50k, zz 40k. Big Red: xx 9081143, 9094761 (602 = 500 samples), zz 9085450 (no output yet).
**2026-11-19 late — Big Red stall diagnosed (likely):** running 10×10 tasks 9081143_12/13/16/18/19/20, 9094761_601/603, 9085450_1–4 (2–8 h) have
NOT EVEN CREATED their Slurm stdout file (StdOut = …/dyn_cut2e-6_w10/logs/<obs>_<job>_<task>.out, on /N/slate), and no CSV; 9094761_602
(nid0444) works (t = 0.20). Pattern = job blocked on a hung /N/slate (or scratch) mount on its node → TIMEOUT, then stuck in CG (processes in
D state cannot be killed) — matches the ~55 CG jobs that never clear. Nodes: 0440 0516 0154 0379 0570 0189 0195 0095 0149 0190. → ticket to Big Red.

**2026-11-21 — squeue (both clusters).**
Quartz 10×10 J2 = 0.5: zz to t = 0.35 12991648_[401-500] and zz to 0.40 12993637_[501-520] and xx to 0.40 12984379_[401-413] are OUT of
the queue (finished; check files); xx to 0.35 12991621: 414–453 done, 454–537 R (495–537 started just now), 538–600 PD; post 12991622 PD.
The t ≤ 0.40 50k+50k set (xx 701–887, zz 701–805) was NEVER submitted (failed 19 Nov, wrong directory). 8×8 xtx 12984658_[212-244]
(user-submitted 19 Nov, not logged): 212–213 R, 214–244 PD.
Big Red: 8×8 J2 = 0.5 stage 2 (t ≤ 0.50, 100 samples, 48 h): xtx 501–512 and ztz 501–515 TIMEOUT at exactly 48 h (CG); xtx 513–532,
ztz 516–528 R (16–46 h); xtx 535–580, ztz 529–580 PD → check how far in t the timed-out tasks got (files are flushed per step).
10×10 on Big Red: every visible 9081143 (xx) and 9085450 (zz) task ended at exactly 12 h (TIMEOUT, CG) = the hung-/N/slate pattern of
19 Nov; 9094761_[601-614] R 14–45 h (check for output), 615–680 PD; 9081143_[33-40], 9085450_[19-40] PD. ≈ 70 jobs stuck in CG
(cancelled 8×8 tiers + timeouts), still counted against the submit limit. No cancelling on Big Red (user rule).
**2026-11-21 — correction (user):** the 10×10 t ≤ 0.40 set (50k xx + 50k zz) WAS run, on other machines (not Quartz/Big Red);
more Quartz submissions only after the current jobs finish. Pool by task ID: the other-machine IDs must not overlap Quartz 401–600 / 501–520 / 701+ or Big Red 1–40, 601–680 (same ID = same seed = duplicate samples).
**2026-11-21 — 8×8 J2 = 0.5 pooling fix.** sp1112 and sp1112gf tasks with the same id share the seed: ids 1–24 are identical files
unless a chain was discarded (27 identical pairs found) → the 18 Nov pool (j1j2_05_8p, paper numbers) counted them twice and its
bootstrap errors are too small. New pool j1j2_05_8q (run_j1j2_05_8_pooled_nov21.py, NOV21-results/j1j2_8x8_J20.5_pooled_20261121):
unfiltered copy dropped for every id present in sp1112gf, sample-weighted, only tasks reaching t = 0.30 → 45 xx / 34 zz tasks,
15.2k / 16.9k independent samples. Big Red stage 2 (501–580) wrote files only for 518, 533–534 (t = 0.30), 536 (0.10).
**10×10 J2 = 0.5: pool only tasks that reach the window end (TFULL=0.35 in j1j2_10_preview_cluster.py).** Mixing tasks that stop at
different t (51k xx at t = 0.20 → 13.5k at 0.35) put jumps into C(k,t); with one task set the X line is xx 1.22(35), zz 1.35(13)
(the xx 0.59 / zz 1.19 split was an artifact). Resolved momenta unchanged.
**2026-11-21 — 10×10 J2 = 0.5: one more step (t = 0.45) + more samples to t = 0.40 (user decision).** Same W(t) as all samples
(2e-6 + w10, split into parts at t = 0.20): each part `W_<obs>_10x10_J20.5_cut2e-6_w10_a8_p<i>of<k>_t8.bin` is restarted with
START_STEP=8 IN_LABEL=RUN_LABEL=<part label> T_MAX=0.45 (pp_propagate_save.jl writes `_t9`); propagate_*.csv logs of t ≤ 0.40 copied
to logs/ first (the restart rewrites them). Expected norm at 0.45 ≈ 0.91–0.93 (8×8 1e-6 analogue: 0.911) → t ≤ 0.45 is a
sensitivity window only. Samples: xx 41–200, 241–280 × 250 and zz 41–170 × 400 to t = 0.40 (now; also give t = 0.35);
after the props: zz 171–230 × 400 and xx 281–340 × 150 to t = 0.45 (240G). IDs avoid 1–40, 201–240, 401–680, 701+.
**2026-11-21 — submitted (Quartz): t = 0.40 → 0.45 restart of the 16-part W(t), 32 CPUs 96G 48 h:** xtx parts 13024048–13024063,
ztz parts 13024064–13024079 (logs: $W/../logs/prop045_<label>_<job>.out; t ≤ 0.40 propagate CSVs backed up to $W/../logs/).
Next: samples to 0.40 (xx 41–200, 241–280; zz 41–170) and, after the props, to 0.45 (zz 171–230, xx 281–340).
**2026-11-21 — bilayer 2×10×10:** new 21 Nov state (c8l4_it1210, +0.101 % / ⟨S²⟩ 0.19 at the checked best parameters) 16 × 500 per
channel: xtx to 0.30, ztz to 0.35; agrees with the 18 Nov state (rms z 0.8–0.9). zz-only at t ≤ 0.35 resolves 12/14 (k_z = 0) and 14/15
(k_z = π), median Δ vs Lohöfer +0.03–0.05 J; Γ at k_z = π still unresolved (S 0.41). Plan: RUN_TAG=it1210 ARRAY=17-48 × 500 both
channels to 0.35 (check W_xtx_..._t7.bin exists first). Paper: compare with literature QMC only (no own SSE/VB/PP-QMC).

**2026-11-22 — J1–J2 J2 = 0.3 for the comparison with the 22×22 VMC of Ferrari & Becca (user).** 4×4 run locally
(benchmarks/mps_pp/run4_j1j2_03.sh: C4v complex α = 8, λ = 4, irrep of the exact GS; 1e-6 + w8 to t = 0.40; exact + PP×exact;
8 × 2000 samples per channel). Exact 4×4 J2 = 0.3: E/N = −2.3319353 (Pauli), lines in superres/exact4/win_exact_lines.csv.
6×6 J2 = 0.3 on the cluster (to submit; warm start from 6×6 J2 = 0.2):
  export ACCOUNT=<account> PART=general
  SIZES=6 J2S=0.3 ITERS=1500 INIT_FROM=/N/slate/$USER/PP-NQS/j1j2-projected/6x6_J20.2/c8l4/rbm_j1j2_6x6_J2_0.2_proj_a8_l4 ./submit_j1j2_projected_large.sh
  STAGE=prop J2S=0.3 RUNS="6:1e-6:8:0.4" ./submit_j1j2_projected_dynamics.sh          # state-independent, can run now (500 GB node)
  STAGE=contract J2S=0.3 RUNS="6:1e-6:8:0.4" ARRAY=1-24 N_SAMPLES=2000 ./submit_j1j2_projected_dynamics.sh   # after training + prop
8×8 J2 = 0.3: Quartz chain of 2026-11-18 (12971141 … 12971516).

**2026-11-22 — status:** 10×10 J2 = 0.5 t = 0.40→0.45 restart (13024048–79) COMPLETE: 32 files at t9 (16 parts × 2 channels;
xtx p10 = 69.0 M strings at 0.45). Norm at 0.40 was 0.9651 (< 98 %), so t ≤ 0.40/0.45 are sensitivity windows only; user runs
the contraction anyway (Quartz arrays 13024080/82/84/87/89 + posts 13024081/83/85/88/90, user-submitted). Norm at 0.45: run w_norm.jl
on the t9 files (symlink dir), sum over parts per channel. 12984658 = 8×8 J2 = 0.5 xtx (c8l4_pp_sp1112gf), not in the paper: pending
227–244 may be cancelled (user decides). 8×8 J2 = 0.3 (Quartz chain): 60 task IDs × 2 channels in results (1–40, 101–120) → copy
to paper/NOV22-results/j1j2_8x8_J20.3. Bilayer 2×10×10 tasks 17–48 run in the coworker's account (tusjain).

**2026-11-22 — J2 = 0.3 more samples (user: window t ≤ 0.30).** 8×8 W(t) still on disk (t6 files present for both channels) →
contraction only: KEEP_W=1 STAGE=contract J2S=0.3 RUNS="8:1e-6:8:0.3" ARRAY=41-100 N_SAMPLES=500 CHUNK_CPUS=32 CHUNK_MEM=64G (Quartz).
Current 8×8 J2 = 0.3 (60 tasks, ~25k/channel, t ≤ 0.30): X 1.08(30), (π,π/2) 1.60(4), (π,3π/4) 1.14(2), (3π/4,3π/4) 1.46(5) J; VMC 22×22
J2 = 0.3: 1.07, 1.39, 0.93, 1.29. 6×6 J2 = 0.3: training (INIT_FROM 6x6 J2 = 0.2) + prop, then contract ARRAY=1-24 N_SAMPLES=2000 KEEP_W=1.

**2026-11-22 afternoon — Quartz queue (user):** throttle removed on the 10×10 J2 = 0.5 arrays 13024080 (xx 41–200), 13024082 (xx 241–280),
13024084 (zz 44–170), 13024087 (zz 171–230), 13024089 (xx 281–340) + posts 13024081/83/85/88/90 (user-submitted 21 Nov after the
t = 0.45 restart). J2 = 0.3: 8×8 more samples xtx 13037594_[41-100], ztz 13037595_[41-100], post 13037596; 6×6 training jp_6_0.3
13037597 (R), check jc_6_0.3 13037598, props pp_xtx_6 13037599 / pp_ztz_6 13037600.

**2026-11-22 — 10×10 J2 = 0.5 re-pool (NOV22 copy, TFULL = 0.35: 146 xx / 132 zz tasks, 36.5k / 52.8k samples):** X 0.97(16), zone
boundary (π, nπ/5) 0.85(7) 0.99(5) 0.94(3) 0.54(4), (4π/5,4π/5) 0.86(3), (3π/5,3π/5) 1.54(6), (4π/5,0) 1.22(14); (3π/5,0) 0.93(55)
(was 1.77 with 13.5k xx: window-limited, two competing lines), M 0.09(49) (soft mode). t ≤ 0.40 thin (3.25k xx / 10.4k zz).
Regenerated: figures/J1J2/fig_j1j2_sizes (panel f), j1j2/fig_j1j2_05_size_compare_iso_t0.35, j1j2_05_10c windows figures.
**2026-11-22 evening — Big Red squeue:** ≈108 jobs in CG. 8×8 J2 = 0.5 stage 2 (no longer in the paper): xtx 501–532 except 518 and
ztz 501–527 TIMEOUT at exactly 48 h (CG); R xtx 535, 538, 543–548, ztz 528–534, 536, 538–543; PD xtx 549–580, ztz 544–580; output
locally only xtx 518/533/534 (t = 0.30), 536 (0.10). 10×10 J2 = 0.5: 9081143 (xx, t ≤ 0.20) finished (15 TIMEOUT in CG); 9085450 (zz,
t ≤ 0.20) 9 TIMEOUT, R 29–31, PD 32–40; 9094761 (xx) TIMEOUT 601/603–605/607/610, R 615, 618–627, PD 628–680; its local files stop at
t = 0.30 (602, 606, 609, 611–614, 616, 617; 621–624 partial). None of the Big Red 10×10 tasks reach t = 0.35 → no change to the
TFULL = 0.35 pool (146 xx / 132 zz tasks) unless 9094761 was submitted with T_MAX ≥ 0.35 (check with sacct: COMPLETED at t = 0.30 → T_MAX = 0.30).
**2026-11-22 — sacct 9094761:** 602, 606, 609, 611–613 COMPLETED (17–21 h) at t = 0.30 → T_MAX = 0.30. Big Red 10×10 adds nothing to
the t ≤ 0.35 production pool; its xx tasks can only enter the t ≤ 0.30 sensitivity column (already pooled by task ID, no overlap).
**2026-11-22 evening — Quartz squeue:** 10×10 J2 = 0.5: xx to 0.35 12991621 R 548–563, PD 564–600 (414–547 done); xx to 0.40 13024080 R 41–54,
PD 55–200; xx to 0.40 13024082 R 241–250, PD 251–280; zz to 0.40 13024084 R 48–51, PD 52–170 (44–47 left the queue); zz to 0.45
13024087 R 171–181, PD 182–230; xx to 0.45 13024089 R 281–288, PD 289–340; posts PD. Long tasks flush every step, so running 0.40/0.45
tasks past t = 0.35 already add to the TFULL = 0.35 pool. J2 = 0.3: 8×8 extra 13037594 xtx R 41, PD 42–100; ztz 13037595 PD 41–100;
6×6 training 13037597 + check 13037598 left the queue (check result to confirm), props 13037599/600 PD (Priority).
**2026-11-22 night — 4×4 J2 = 0.3 PP-NQS done (local, benchmarks/mps_pp/cmp4_j1j2_03, 8 tasks × 2000 per channel, task bootstrap):**
t ≤ 0.30 lowest line vs exact 4×4: M 0.641(10) / 0.647, (π/2,π) 1.657(13) / 1.627, (π/2,π/2) 2.172(32) / 2.173, X 1.724(76) / 1.669,
(0,π/2) 1.848(113) / 1.853 (S 0.29); median |Δ| 0.006 J, max 0.055 J (X, within 1σ). Window alone (exact dynamics) +0.007–0.04 J.
State: C4v α = 8, Marshall prior, +0.004 %, fidelity 0.99995. Table: superres/exact4/j1j2_03_4x4_lines.csv (script superres/j1j2_03_4x4.py).
**2026-11-22 — user decision: J2 = 0.3 goes into the paper.** Wait for Quartz 6×6 props 13037599/600 (+ contraction ARRAY=1-24
N_SAMPLES=2000 KEEP_W=1 after them) and 8×8 extra 13037594/95 (41–100), then: re-pool 8×8 (t ≤ 0.30), 6×6 analysis, fig_j1j2_sizes
J2 = 0.3 row, text edits (intro count, runs table, median sentence, Results paragraph, prior sentences, appendix subsection).
**2026-11-22 ~19:30 — 6×6 J2 = 0.3 dynamics moved to Big Red** (from ~/file-transfer-NQS/cluster after copying the Quartz submit script,
md5 4e9ffb3d…): props pp_xtx_6 9131045, pp_ztz_6 9131046 (128G, 12 h, PD Priority); contraction xtx 9131047_[1-24], ztz 9131048_[1-24]
(2000 samples, 32 CPUs, 96G, 8 h; afterany on the props); post 9131049. Quartz duplicates 13037599/600 to be cancelled/held.
6×6 J2 = 0.3 state check: E/N −2.247849(100) Pauli (−0.561962 S·S), var/N 0.036, ⟨S²⟩ 0.013 — passes; ΔE ≤ 0.94 % by concavity of E(J2)
between the exact 6×6 values at 0.2 and 0.5 (no tabulated 0.3 value found).
Checker for stuck/timed-out tasks: cluster-submission/cluster/check_task_files.py <results_dir> [ids].
**2026-11-22 ~21:00 — new copies analysed (NOV22-results/c8l4_pp1118 = other-machine 10×10 tasks 701–805; bilayer-projected/... it1210 tasks 1–27).**
10×10 J2 = 0.5 re-pool (sources NOV22B + NOV22 + older): TFULL 0.35 → 198 xx / 230 zz tasks, 49 500 / 92 000 samples: X 0.96(12),
(π,nπ/5) 0.85(6) 0.95(4) 0.92(3) 0.54(3), (4π/5,4π/5) 0.86(2), (3π/5,3π/5) 1.50(5), (4π/5,0) 1.21(13), (3π/5,0) 1.19(38) window-limited,
M soft. TFULL 0.40 → 53 xx / 122 zz, 13 250 / 48 800: X 0.93(16), resolved lines within 0.1 J. Outputs out/pool_nov22eve_T035/_T040
(T035 restored as the live out/poles files); fig_j1j2_sizes + working fig_j1j2_10x10_t035_vs_t040 redrawn; soft-mode rule (≥20 % weight at
−0.5<ω≤0.05 → drawn at 0, as fullbz.py) added to fig_j1j2_sizes panels (M at t≤0.40 had been drawn at the 0.98 J pole).
Bilayer 2×10×10 (it1210): zz-only t ≤ 0.35, 19 tasks/9 500: k_z=0 13/14 resolved, median +0.026 J vs Lohöfer 2×20×20; k_z=π 14/15, +0.033 J.
iso t ≤ 0.30 (19 xx + 27 zz): +0.12 / +0.10 J (as 8×8 production). fig_bilayer_sizes redrawn (bil10zz poles, 19 tasks). Main figure stays
on 8×8 until xtx 21–48 / ztz 28–48 are in.
**2026-11-22 ~22:15 — figures updated for tomorrow's upload (not uploaded):** main fig_bands_frustrated now 6 panels (bottom: 8×8 J2 = 0.2,
6×6 J2 = 0.5, 10×10 J2 = 0.5 from pool_nov22eve_T035 with VMC 22×22 at 0.45/0.55); fig_bilayer_sizes 10×10 column = (2xx+zz)/3 at t ≤ 0.30
(19 xx + 27 zz); fig_j1j2_sizes panel f = new pool + soft-mode rule. Captions/text to update tomorrow. Bilayer t = 0.35 tasks: keep (user
asked about cancelling; advised against — every 0.35 task writes its 0.30 data on the way).
**2026-11-22 ~22:40 — user: 10×10 J2 = 0.5 figures at t ≤ 0.40** (Fig. 3f and fig_j1j2_sizes f; switch J10WIN, default "0.40"; pool
out/pool_nov22eve_T040: 53 xx / 122 zz tasks, 13 250 / 48 800 samples; retained norm 96.5 % < 98 % rule → state as a deliberate exception
in the text, like the bilayer t ≤ 0.35). Lines at t ≤ 0.40: X 0.93(15), (π,nπ/5) 0.75(9) 0.92(5) 0.86(3) 0.50(4), (4π/5,4π/5) 0.85(3),
(3π/5,3π/5) 1.46(6), (2π/5,2π/5) 1.73(19), M soft (pole −0.04 J, zero within error). Draft paragraph still quotes t ≤ 0.35 → update tomorrow.
**2026-11-22 ~23:30 — Big Red:** 6×6 J2 = 0.3: props 9131045/46 HELD (JobHeldUser; W(t ≤ 0.30) already written by Quartz 13037599/600),
contractions xtx 9131047_[1-24] / ztz 9131048_[1-24] released from the dependency (PD Priority), post 9131049. 8×8 J2 = 0.2 extra samples
(Σ–Γ weak points): xtx 9133962_[301-400], ztz 9133963_[301-400] (500 each, t ≤ 0.30, 32 CPUs 64G 4 h), post 9133964. Big Red is mostly busy
with 8×8 J2 = 0.5 stage 2 (9076391/92, not in the paper) and 10×10 9094761 (t ≤ 0.30, sensitivity only).
**2026-11-22 ~23:40 — user: cancel 8×8 J2 = 0.5 stage 2 on Big Red (not in the paper).** Command given: scancel 9076391 9076392 9076393
(+ optional pending posts of the old 8×8 J2 = 0.5 tiers 9076518 9076521 9080402 9080565). Files already written stay in
j1j2-projected/8x8_J20.5/c8l4_pp_sp1112gf/dyn_cut1e-6_w10/results.
**2026-11-23 — Quartz squeue (user paste):** finished since the 22 Nov evening squeue: 10×10 J2 = 0.5 xx to 0.35 12991621 548–562 (R 563–571,
PD 572–600); xx to 0.40 13024080_41 (R 42–63, 42–48 at 1.0–1.4 d; PD 64–200) and 13024082 241–242 (R 243–257, PD 258–280); zz to 0.40
13024084 48–53 (R 54–58, PD 59–170); zz to 0.45 13024087 171–181 (R 182–189, PD 190–230); xx to 0.45 13024089 none (R 281–297, 281–288 at
>15 h; PD 298–340); posts PD (Dependency). t ≤ 0.40 gain so far ≈ +3 xx / +17 zz tasks (+750 / +6 800 samples); xx stays the bottleneck.
8×8 J2 = 0.3 extra: xtx 13037594 41–48 done, R 49, PD 50–100; ztz 13037595 41–47 done, R 48, PD 49–100 — one task at a time per
channel (≈ 50 left each); post 13037596 PD.
**2026-11-23 — NOV23 copy (paper/NOV23-results, files changed since 22 Nov 10:00):** 10×10 J2 = 0.5 96 xtx / 43 ztz files; 8×8 J2 = 0.3
xtx 41–49 (49 partial), ztz 41–48 (48 partial); 6×6 J2 = 0.3 1 xtx + 1 ztz (+ geometry); 8×8 J2 = 0.2 xtx 301 (partial); bilayer 2×10×10:
nothing matched (path or no new files — to check). 8×8 J2 = 0.3 re-pooled (pooled links in paper/NOV23-results/pooled/j1j2_8x8_J20.3,
68 xx / 67 zz tasks to t = 0.30, was 60/60): lines move ≤ 0.1 J except weak momenta; protocol_bands.py SYS j1j2_03_8 now reads the pooled dir.
10×10 re-pool → out/pool_nov23_T030/T035/T040 (j1j2_10_preview_cluster.py: NOV23 source first); figure scripts now read pool_nov23_*.
**2026-11-23 — Big Red squeue (user paste):** 8×8 J2 = 0.5 stage 2 9076391/92 still R (≈45 tasks, 529–559) + PD 557/560–580 → the
22 Nov scancel did not take effect. NEW 9134008_[44-100] xtx / 9134009_[45-100] ztz (pc_*_8) + post 9134010: if these are 8×8 J2 = 0.3,
their task ids overlap Quartz 13037594/95 (44–100): same seeds and same output files in the shared results dir. 6×6 J2 = 0.3: 9131047
R 1–3, PD 4–24; 9131048 R 2, PD 3–24 (ztz 1 done); props 9131045/46 held (W from Quartz). 8×8 J2 = 0.2 extra: 9133963_301 R, 302–400 PD.
10×10 9094761 R 618–635 (t ≤ 0.30 only). Many CG on hung nodes.
**2026-11-23 — 10×10 J2 = 0.5 re-pool (NOV23 copy):** t ≤ 0.30 380 xx / 365 zz tasks (80 650 / 113 200); t ≤ 0.35 241 / 250 (59 450 /
100 000); t ≤ 0.40 62 / 142 (14 900 / 56 800). t ≤ 0.40 lines: X 0.89(13), (π,nπ/5) 0.76(8) 0.91(4) 0.88(3) 0.49(4), (4π/5,4π/5) 0.84(3),
(3π/5,3π/5) 1.48(7), (4π/5,0) 1.12(13), M soft; 0.35 → 0.40 shifts ≤ 0.07 J, all downward. X 0.99 → 0.91 → 0.89 (weight 79 → 70 %).
Regenerated fig_bands_frustrated, fig_j1j2_sizes, fig_j1j2_10x10_three_windows; merged Results-and-discussion .tex numbers updated.
**2026-11-23 — 8×8 J2 = 0.3 (π/2,π/2) is sampling-limited at the 20 % weight cut:** t ≤ 0.30 central fit 1.35 J pole at 24 % (just over
the cut) + 2.37 J at 76 %; bootstrap median 2.00, sd 0.32 (28/71/101 replicas in [1,1.5)/[1.5,2)/[2,2.5)). J2 = 0.2 with 65k/66k samples:
2.17(13), single clean pole. → J2 = 0.3 needs ~60k+ per channel (Quartz 49–100 gives ~60k; Big Red extra with NEW ids 121+ for more).
**2026-11-23 — S–S 8×8 M negative pole diagnosed (scratch ss_m_diag.py / ss_m_tests.py):** iso M pole t ≤ 0.30: 0.72 −0.177(60), 0.80
−0.093(49). Not sampling (10k/20k/32k samples per channel: mean −0.165/−0.167/−0.171, only spread shrinks); not window (same 16 tasks to 0.40:
0.72 −0.145(69)/−0.138(53)/−0.136(40) at t ≤ 0.30/0.35/0.40; 0.80 −0.04/−0.03/−0.10); xx = zz within errors (no SU(2) signal); no outlier
tasks; first moment +0.21/+0.23 J with ⟨ω⟩S(M) ≈ 2.6 as on 6×6 (sum rule fine). Exact 4×4 signal: single line 0.51 (0.72) / 0.54 J (0.80),
98 % weight, identical at t ≤ 0.25–1.0; trained 4×4 state 0.48–0.53. 1/N tower scaling from 16 sites → ≈ 0.13 J on 8×8. → the shift is in
the 8×8 α = 4 states (V = 0.045, largest of all states), fixable only by a better state, not by samples or window.
**2026-11-23 — user: retrain 8×8 S–S (0.72, 0.80) and re-contract.** New wrapper cluster-submission/cluster/retrain_ss8_a8.sh
(STEP=train | prop | contract): α = 8, p4g + bond moves 0.5, TRAIN_NCHAINS 16 / NBURN 100, ITERS 1500, 3 × 24 h, 48G → folders
ss_8x8_jp<J'>/c8l4_v2; prop to t = 0.35 (240G, 96 h, fresh W, REUSE_W=0); contract 80 × 500 per channel, NBURN 1000, 48 h, after the
checks pass (⟨S²⟩ ≲ 0.03, var/N ≲ 0.08, robust ≈ plain E/N, E/N below α = 4: 0.72 −1.56718, 0.80 −1.78123 Pauli). Old α = 4 states:
V 0.060/0.045, ⟨S²⟩ 0.11/0.095, 239/129 reverts. First-moment figure: figures/appendix/fig_first_moment_M (superres/first_moment_M.py),
text + bib in paste_blocks/ss_first_moment_literature.tex.
**2026-11-23 — Big Red: 9134008/09 [44–100] + post 9134010 = 8×8 J2 = 0.3 contraction (user command: STAGE=contract J2S=0.3 RUNS=8:1e-6:8:0.3
ARRAY=44-100 N_SAMPLES=500 CHUNK_CPUS=32 TASK_TIME=04:00:00).** Same task ids as Quartz 13037594/95 (44–100) → same seeds, same output files
in the shared results dir (no new statistics; files overwritten). Free ids for J2 = 0.3 extras: 121+ (101–120 already used, to t = 0.40).
S–S retraining package unpacked on Big Red at ~/ss8-pkg (tarball ss8_pkg_20261123.tgz); dry run OK (α = 8, ITERS 1500, 16 chains, bond
moves 0.5, env ~/file-transfer-NQS/env, output c8l4_v2).
**2026-11-23 10:00 — local test of the new S–S recipe:** α = 8, p4g + bond moves 0.5, 16 chains × 100 burn-in, 4000 samples, ITERS 1500,
5 threads each, 0.72 and 0.80 in parallel → local_4x4_checks/data/shastry_sutherland/ss8_a8_v2/ (train_jp*.out, rbm_ss_8x8_jp*_proj_a8_l4.*).
Old cluster α = 4 for comparison (last-100 medians, Pauli): 0.72 E/N −1.56718, var/N 0.147, ⟨S²⟩ 0.110, 239 reverts; 0.80 −1.78123, 0.144,
0.095, 129 reverts. Big Red retraining (same recipe) + prop submitted 09:56 from ~/ss8-pkg (W dirs on scratch created, jobs queued).
NOV24 copy (09:59): 8×8 J2 = 0.3 adds only ztz 48 (xtx 49 still partial) → 68 xx / 68 zz; lines unchanged ((π/2,π/2) t ≤ 0.30 1.34(34),
boot median 2.02). Files 47/48 xtx re-copied are identical to NOV23 (same seed).
**2026-11-23 10:30 — NOV-23-TUSHAR copy (paper/NOV-23-TUSHAR):** (1) bilayer 2×10×10: no new tasks at t ≤ 0.30 (19 xx / 27 zz, as 22 Nov);
t ≤ 0.35: 3 xx / 27 zz (iso at 0.35 still impossible). Rest (xx 21–48, zz 28–48) runs with T_MAX 0.30 → final 24 000 samples/channel at
t ≤ 0.30. (2) 10×10 J2 = 0.5 other-machine tasks 701–805: zz all 105 to 0.40 (was 96); xx to 0.40 51 (was 40), to 0.35 61, to 0.30 89 →
re-pooled into out/pool_nov23b_T030/T035/T040 (source NOV23T first). (3) NEW 10×10 J2 = 0.2 state (c8l4, α = 8, 3000 iters, 136 reverts):
check E/N −2.368815(77) Pauli = −0.592204 J, var/N 0.0597, ⟨S²⟩ 0.077(6), 0.3 % samples beyond clip; last-100 V 0.013. Propagation (2e-6, w8)
to t = 0.40 done (13 Nov); no contraction yet.
**2026-11-23 ~10:45 — 10×10 J2 = 0.5 re-pool with NOV-23-TUSHAR (out/pool_nov23b_T030/T035/T040):** t ≤ 0.30 413 xx / 365 zz (88 900 /
113 200); t ≤ 0.35 250 / 257 (61 700 / 102 800); t ≤ 0.40 73 / 151 (17 650 / 60 400). t ≤ 0.40 lines: X 0.83(13), (π,nπ/5) 0.79(8) 0.87(6)
0.89(3) 0.51(4), (4π/5,4π/5) 0.84(3), (3π/5,3π/5) 1.50(6), (4π/5,0) 1.05(17), M −0.06(14) (56 %); 0.35 → 0.40 shifts ≤ 0.09 J, all down;
X 1.02 → 0.92 → 0.83 (weight 82 → 67 %); first moment at M 0.420(43) J. Figures regenerated (Fig. 3, sizes, three windows, first moment) and
staged; merged Results text updated (9 numbers).
**2026-11-23 10:50 — coworker package for the S–S 8×8 retraining:** cluster-submission/packages/ss8_pkg_coworker_20261123.tgz (163 kB,
sha256 fb3fb099eee4…) + README_SS8.md. Stand-alone: bundled env/ (PauliOperators nmayhall df3430bd; run env/setup_env.sh once), ACCOUNT
required, same recipe as ~/ss8-pkg on Big Red (α = 8, p4g + bond moves, 16 chains × 100, 1500 iters; prop t ≤ 0.35; contract 80 × 500,
NBURN 1000; N_CHUNKS/ARRAY overridable). Output under the coworker's own /N/slate and /N/scratch. NB: the user's own ~/ss8-pkg prop was
submitted 09:56 on Big Red — avoid running the same thing twice.
**2026-11-23 ~11:20 — Big Red squeue:** S–S 8×8 v2 submitted from ~/ss8-pkg: training 9140607 (0.72 s1, PD Priority) → 9140608/09 → check
9140610; 9140611 (0.80 s1, PD) → 9140612/13 → check 9140614; prop 9140615–18 (PD Priority). Stage-2 8×8 J2 = 0.5 9076391/92 still R (~44
tasks; cancel decided 22 Nov not done). 9134008/09 (J2 = 0.3 duplicate ids) 44–45 done, 46–100 PD. 6×6 J2 = 0.3 9131047 R 2–3 / 9131048 R 2;
8×8 J2 = 0.2 extra 9133962_302 R; 10×10 9094761 R 615–636 (t ≤ 0.30 only), PD 637–680. Quartz 8×8 J2 = 0.3 tasks: xx ≈ 1.9 h, zz ≈ 0.7 h
each at 32 CPUs (to t = 0.30; timing files of tasks 1–40) — the delay is queue priority (no array throttle).
**2026-11-23 ~11:30 — Big Red (user):** stage-2 8×8 J2 = 0.5 9076391/92/93 cancelled (all tasks CG). Duplicate J2 = 0.3 9134008/09/10 cancelled;
resubmitted as 9141458 (xtx) / 9141459 (ztz) [121–177], post 9141460 (PD Priority). Still held: 9131045/46 (6×6 J2 = 0.3 props, not
needed — W from Quartz; releasing would recompute W under the running contractions). Everything new PD (Priority) until the CG nodes clear.
**2026-11-23 11:45 — coworker package for J2 = 0.3 extra samples:** cluster-submission/packages/j1j2_03_pkg_coworker_20261123.tgz (336 kB,
sha256 435a1dc9f030…) + README_J1J2_03.md. States: 8×8 (local marshall/state_8x8 copy) and 6×6 (copied today from Quartz to
local_4x4_checks/data/j1j2_J2_0.3/state_6x6; 1500 iters, E/N −2.2482 Pauli, ⟨S²⟩ 0.012). Wrapper cluster/run_j1j2_03_extra.sh: STEP=place,
STEP=submit → prop to t = 0.30 (8×8 200G/48 h, 6×6 128G/24 h) + contraction 8×8 tasks 201–260 × 500 (32 CPUs, 64G, 4 h), 6×6 tasks 25–48
× 2000 (32 CPUs, 96G, 12 h), KEEP_W=1. Task ids disjoint from ours (8×8: 1–177 used; 6×6: 1–24) → pool by task id.
**2026-11-23 ~14:30 — local S–S 8×8 α = 8 v2 stopped at it ≈ 890 (η scale at the floor 1/32; reverts accelerating after it 780: 0.72 13,
0.80 18; v2 best E/N 0.72 −1.57486, 0.80 −1.78421 at it 875 — already below the old α = 4 states).** Continuation v3 from the v2 .cur
(it 875) in local_4x4_checks/data/shastry_sutherland/ss8_a8_v3: PERSIST_CHAINS=1 (re-anchor instead of repeated revert), TRAIN_NCHAINS=64,
PERSIST_BURN0=3000, PERSIST_NBURN=20, S2_LAMBDA=8, S2_SUBSET=2000, N_SAMPLES=4000 (×2 late), fresh η scale 0.25, ITERS=500, 5 threads each.
If it works, the Big Red/coworker recipe should switch to persistent chains too.
**2026-11-23 ~15:05 — v3 continuation stopped (flat at iteration 100: 0.72 −1.444, var/N 21; 0.80 −1.667, var/N 17).**
**6×6 S–S long-chain check (128 chains × 2000 sweeps, 40 000 samples, local_4x4_checks/data/shastry_sutherland/ss6_longchain_check):**
0.72 c4l4 (state used for the 6×6 bands): E/N −1.3867 (+13.2 % vs DMRG −1.59716), var/N 15.6, ⟨S²⟩ 1.69, 3525/40 000 samples beyond the
clip, robust −1.4872 (+6.9 %); its training (short chains) read −1.58715, var 0.110, ⟨S²⟩ 0.037. 0.80 c4l4 (= local g8, same .sym):
−1.7577 (+2.45 % vs −1.80184), var/N 3.56, ⟨S²⟩ 0.30, 686 beyond clip, robust −1.7915 (+0.58 %); training read −1.79589. Local 0.72 g8:
−1.5566 (+2.5 %), var/N 7.1, ⟨S²⟩ 1.0(7), 716 beyond clip. → 6×6 is NOT a clean fallback; all S–S RBM states trained with short chains
carry a hidden high-energy, spin-contaminated component.
**Recipe v3 for the cluster (from scratch, persistent chains):** cluster-submission/cluster/retrain_ss8_a8.sh (md5 beeece7f…) — LAMBDA 8
(folder c8l8_v3), TRAIN_NCHAINS 64, TRAIN_EXTRA="PERSIST_CHAINS=1 PERSIST_BURN0=3000 PERSIST_NBURN=20", S2SUB 2000, TRAIN_MEM 16G,
CHECK_EXTRA="NCHAINS=128 NBURN=2000", PROP_MEM 64G, contract NBURN 3000 / CHUNK_MEM 32G, and links the c8l4_v2 W(t) (labels have a8,
not λ) so the queued props 9140615–18 stay useful. submit_ss_projected_large.sh gained TRAIN_EXTRA / CHECK_EXTRA pass-through (md5 f2b46d8e…).
Coworker S–S package rebuilt (packages/ss8_pkg_coworker_20261123.tgz, sha256 62479c36e4e7…, README_SS8.md; extracts to ~/ss8-pkg).
Big Red (user's call): scp both files to ~/ss8-pkg/cluster; scancel 9140607 9140608 9140609 9140610 9140611 9140612 9140613 9140614 (keep
props 9140615–18); STEP=train ./retrain_ss8_a8.sh.
**Local v4 test (local_4x4_checks/data/shastry_sutherland/ss8_a8_v4, launch.sh/progress.sh):** same recipe from scratch, 8×8 0.72 / 0.80
(4 threads, 1500 it) + 6×6 0.72 validation vs DMRG (3 threads, 800 it). NB: J2 = 0.3 coworker README extracts to ~/j1j2-03-pkg/j1j2-03-pkg
(its `cd ~/j1j2-03-pkg/env` lines need the extra level) — not fixed.
**2026-11-23 evening — Quartz squeue (user paste):** finished since the morning squeue: 10×10 J2 = 0.5 xx to 0.35 12991621 563–565
(R 566–573, PD 574–600); xx to 0.40 13024080 42–48 (R 49–65, PD 66–200) and 13024082 243–247 (R 248–259, PD 260–280); zz to 0.40
13024084 54–57 (R 58–60, PD 61–170); zz to 0.45 13024087 182–184 (R 185–191, PD 192–230); xx to 0.45 13024089 281–283 (R 284–299,
PD 300–340); posts PD. 8×8 J2 = 0.3 extra: xtx 13037594 49–50 done (R 51, PD 52–100), ztz 13037595 48–50 done (PD 51–100, none R).
Reminder: ids 44–100 duplicate Big Red 9134008/09 (same seeds) — independent J2 = 0.3 samples come from ids 121+ / coworker 201–260.
**2026-11-23 evening — Big Red squeue (user paste):** R: 10×10 J2 = 0.5 9094761 615–646 (t ≤ 0.30), PD 647–680; 8×8 J2 = 0.3 9141458
xtx R 124–125, PD 126–177 and 9141459 ztz R 121/124/125, PD 126–177; 8×8 J2 = 0.2 extra 9133962 xtx R 307, PD 308–400 and 9133963 ztz
R 305/308, PD 309–400; 6×6 J2 = 0.3 9131047 xtx R 5/7/8/9, PD 10–24 and 9131048 ztz R 4/6, PD 7–24; S–S W(t) props 9140615/16 R (~4 h),
9140617/18 PD. 9134008/09 (J2 = 0.3 ids 44–100, duplicates of Quartz) no longer listed. ~70 CG entries on hung nodes (old arrays
9076391/92, 9080400/01/563/564, 9081143, 9085450, 9094761 600s, 9140607 ssp_8) — not touched. S–S v3 training (ssp_8_*/ssc_8_*) not in
the queue: STEP=train not yet submitted after the 9140607–14 cancel; retrain_ss8_a8.sh now passes VAR_SPIKE=10 (copy before submitting).
**2026-11-23 evening — coworker status (screenshot):** bilayer 2×10×10 to t = 0.30 (48 tasks per channel): Big Red ztz 6 R / 4 PD
(~8 h each, done Tue 24 early morning), Big Red xtx 9 R / 3 PD (~17 h each, done Tue 24 evening), Quartz xtx 33–38 R (done Tue 24
6–9 am), Quartz xtx 39–48 + ztz 41–48 (18 PD) → full bilayer pool Wed 25 night / Thu 26 morning (Quartz priority limits it to ~6 tasks
at once). J1–J2 J2 = 0.5 10×10 xtx only (ztz finished): 53 R finish by Wed 25 morning, 80 PD at ~36 h each → all done ~Fri 27 (Sat 28).
Plan: re-pool bilayer iso t <= 0.30 with each copy (draftnote in the band caption / tab:compare until the 48/48 pool), final Thu 26;
10×10 J2 = 0.5 t <= 0.40 re-pool at each copy, final ~Fri 27–Sat 28.

**2026-11-25 morning — Quartz squeue (user paste):** finished since the 23 Nov evening squeue: 10×10 J2 = 0.5 xx to 0.35 12991621 566–578 (R 579–587, PD 588–600); xx to 0.40 13024080 49–66 (R 67–82, PD 83–200) and 13024082 248–261 (R 262–274, PD 275–280); zz to 0.40 13024084 58–69 (R 70–74, PD 75–170); zz to 0.45 13024087 185–197 (R 198–205, PD 206–230); xx to 0.45 13024089 284–300 (R 301–314, PD 315–340); posts 12991622, 13024081/83/85/88/90 PD (dependency). 8×8 J2 = 0.3 extra: xtx 13037594 51–64 done (R 65, PD 66–100), ztz 13037595 51–65 done (PD 66–100, none R); post 13037596 PD. For the Wed-evening freeze: copy these results and pool locally (finalize.py); the posts will not run before the freeze. Keep all Quartz tasks running (later version).
**2026-11-25 morning — Big Red squeue (user paste):** no array task pending any more. 10×10 J2 = 0.5 (t ≤ 0.30) 9094761: R 637/638/642/644/645/649/650/657/659/661/666/667/674/675/677/680 (1-06:40 to 1-20:41, 2-day wall), CG 620/626/628/629 at the 2-day wall, rest of 615–680 left the queue. 8×8 J2 = 0.3 extra 9141458/59 and 8×8 J2 = 0.2 extra 9133962/63: all left the queue except CG entries at the 4 h wall (9141458_142; 9141459_129/139/145/166; 9133962_307/315/335/354/362/386/392; 9133963_318/340/343/345/346/362/365/374). 6×6 J2 = 0.3 9131047: CG 5/24 at the 8 h wall, 9131048 gone. Old CG 9085450_34/38. S–S W(t) props 9140615/16 R (~1-18:40); 9140617/18 gone. Held: 9131045/46 (pp_xtx_6 / pp_ztz_6, JobHeldUser). Posts 9141460, 9133964, 9131049, 9094762, 9085451 PD (dependency; the CG tasks block them). For the freeze: pool locally from the result files (only tasks that reached the window count).
**2026-11-25 ~12:45 — bilayer 2×10×10 to t = 0.35 (user's Quartz account, for the window-limited (π/5,0,0) and (3π/5,0,0), next version):** it1210 state copied from the coworker's 25 Nov snapshot to /N/slate/abachhar/PP-NQS/bilayer-projected/bilayer_10x10_Jp1/c8l4_it1210 (md5 b7138be6c81b30809740729292c59f47 checked on Quartz). KEEP_W=1 STAGE=contract RUN_TAG=it1210 RUNS=10:1e-6:8:0.35 ARRAY=101-148 (new seeds; 1–48 used): xtx 13087611_[101-148], ztz 13087612_[101-148], post 13087613. W(t) reused from c8l4/dyn_cut1e-6_w8/W on Slate (t6, t7 both channels). 500 samples/task, 64 CPUs, 200G, 24 h. Pool later with the coworker's 27 zz / 3 xx tasks that reach 0.35. Also asked: 8×8 J2 = 0.3 extra contraction ARRAY=301-500 on Quartz (W on scratch, t6 both channels) — job ids not yet logged.
**2026-11-24 ~12:10 — 16-site bilayer, larger truncation (user: "use 1e-7 w12", t <= 0.40, on the cluster):** local w10 test
(PP×exact, 1e-6 + w10, t <= 0.30) brought (0,0,π) from 2.403 to 2.711 (exact 2.773) and M k_z=π from 0.449 to 0.618 (exact 0.700).
Package patched with the tbilayer16 lattice + point group (cluster/lattices.jl, projected.jl; .bak_20261124), state
trained/tbilayer16/tb16_a8.bin (md5 493fcd94…), cluster/submit_tbilayer16_w12.sh (prop 240G/16 cpus + 8 contraction tasks per channel,
2000 samples, same seeds as local). Local smoke test of prop + contraction on tbilayer16 passed.
**2026-11-25 evening — Big Red squeue (user paste):** 6×6 J2 = 0.5 extra samples (tasks 25–72, user-submitted, < 20 h wall): xtx 9169584_[25-72] all 48 R (1:03–4:43); ztz 9169585 R 28/29/46/50/53/57/60/62/72 only (other 39 left the queue → check result files); post 9169586 PD (dependency). 10×10 J2 = 0.5 (t ≤ 0.30, sensitivity only) 9094761 R 649/650/657/659/661/666/667/674/675/677/680 (1-15 to 1-22). S–S W(t) props 9140615/16 R 2-03. Held: 9131045/46. Posts 9141460, 9133964, 9131049, 9094762, 9085451 PD (dependency). Not in the 26 Nov freeze; pool 6×6 J2 = 0.5 tasks 25–72 for the next version.
**2026-11-26 — Big Red + Quartz squeue (user paste):** Big Red: 8×8 J2 = 0.3 extra contraction ARRAY=301-500 (FORCE_SUBMIT=1, 500 samples, 32 CPUs, 64G, TASK_TIME 8 h) = xtx 9172751, ztz 9172752, post 9172753 (PD dependency); still R: xtx 400/401/403/420/424/425/428/450/451/457/476/488/489/494, ztz 432/442/455/459/460/461/465/473/486/487 (5–7.7 h, close to the 8 h wall; Quartz needed ~1.9 h xx / 0.7 h zz), the rest left the queue → sacct. 6×6 J2 = 0.5 9169584/85 all left the queue, post 9169586 PD. 10×10 9094761 gone. S–S props 9140615/16 R 2-21. Held 9131045/46. Quartz: 8×8 J2 = 0.3 13037594/95 PD 76–100 (≤ 75 done). Bilayer t ≤ 0.35 13087611/12: R 101–107 (up to 16 h of the 24 h wall), PD 108–148. 10×10 J2 = 0.5 extensions: 12991621 R 591–598, PD 599–600; 13024080 R 79–93, PD 94–200; 13024082 R 272–280; 13024084 R 82–86, PD 87–170; 13024087 R 210–215, PD 216–230; 13024089 R 309–324, PD 325–340. Posts PD.
**2026-11-26 — 8×8 J2 = 0.3, longer window for the window-limited Γ–X′ points (next version):** W(t) on scratch reaches t8 = 0.40 in both channels (…/8x8_J20.3/c8l4/dyn_cut1e-6_w8/W). Retained norm (xx / zz): 0.9969 / 0.9969 at t = 0.30, 0.9875 / 0.9875 at 0.35, 0.9643 / 0.9644 at 0.40 → t ≤ 0.35 passes the 98 % rule; t ≤ 0.40 only as a check (as 10×10, 96.5 %). Old t ≤ 0.40 task 101 timing (64 CPUs, 500 samples): grouping ≈ 2 h/task fixed, contraction ≈ 2.1 h xx / 0.5 h zz per 500 samples, peak RSS 53 GB. Proposed (Quartz): KEEP_W=1 STAGE=contract J2S=0.3 RUNS="8:1e-6:8:0.4" ARRAY=601-650 N_SAMPLES=2000 CHUNK_CPUS=64 CHUNK_MEM=128G TASK_TIME=16:00:00 (ids 601–650 unused). Job ids: pending.
User 2026-11-26: production window for this 8×8 J2 = 0.3 run is t ≤ 0.40 (norm 96.4 %, same exception as 10×10 96.5 %); t ≤ 0.30 / 0.35 reported as the window-convergence check. Next version: add 8×8 J2 = 0.3 to the norm-exception sentence (Nov26-overleaf.tex L684) and to tab:norm.
**2026-11-26 ~13:50 — Quartz cleanup (user):** cancelled 8×8 J2 = 0.3 t ≤ 0.30 extras 13037594/95 (task 76 was 11 min in) + post 13037596, and the PENDING tasks of the 10×10 J2 = 0.5 arrays 12991621 (599–600), 13024080 (94–200), 13024084 (87–170), 13024087 (218–230), 13024089 (326–340); their ~55 running tasks finish (posts 12991622, 13024081/83/85/88/90 wait for them). Bilayer t ≤ 0.35 13087611/12 kept. 8×8 J2 = 0.3 t ≤ 0.40 (601–650) not yet in the queue at this point.
**2026-11-26 ~14:00 — 8×8 J2 = 0.3 t ≤ 0.40 submitted (Quartz):** xtx 13100842_[601-650], ztz 13100843_[601-650], post 13100844 (2000 samples, 64 CPUs, 128G, 16 h; W(t) from scratch). Production window t ≤ 0.40 (norm 96.4 %), check at 0.30 / 0.35; pool with the old t ≤ 0.40 tasks 101–120. The ~55 running 10×10 tasks still run (only pending ones were cancelled).
**2026-11-26 ~14:05 — Quartz:** user cancelled all running 10×10 J2 = 0.5 tasks too (12991621, 13024080/82/84/87/89); their posts 12991622, 13024081/83/85/88/90 now runnable (None) and combine what finished. Queue: 8×8 J2 = 0.3 t ≤ 0.40 13100842/43 PD (Priority), bilayer 13087611/12 R 101–109, PD to 148.
**2026-11-26 — Quartz:** user holds the pending bilayer t ≤ 0.35 tasks (13087611 109–148, 13087612 110–148) so the 8×8 J2 = 0.3 t ≤ 0.40 run (13100842/43) goes first; running bilayer tasks 101–109 continue. Release with scontrol release 13087611 13087612.
**2026-11-26 — bilayer xx resubmitted with 48 h:** xx tasks reach only t = 0.30 in ~18 h (24 h limit too short for the 0.35 step). New xtx 13100947_[102-148] (500 samples, 64 CPUs, 200G, 48 h, same ids/seeds, FORCE_SUBMIT) + post 13100948; to hold behind 8×8 J2 = 0.3. Old 13087611_[102-148] to be cancelled; 13087611_101 left running (6 h left). zz 13087612 unchanged (24 h is enough: 101/102 reached 0.35).
**2026-11-26 ~14:20 — Quartz queue:** 8×8 J2 = 0.3 13100842/43 [601–650] PD (Priority) + post 13100844; bilayer xx 13100947 [102–148] held, old xx 13087611 only 101 R (18 h); zz 13087612 R 103–110, [111–148] held; posts 13087613, 13100948 PD; 10×10 posts 12991622, 13024081/83/85/88/90 PD (Priority).
**2026-11-27 ~18:30 — 8×8 J2 = 0.3 t ≤ 0.40 partial pool (next version):** copied 601–650 (tarball j1j2_8x8_J03_t040_1127_1823.tgz → paper/Nov26-result/new_8x8_J03_t040; 49 zz to 0.40, ztz 603 TIMEOUT 8 h and absent; xx 38 to 0.40, 11 to 0.35, 1 to 0.30, 12 still running). Pooled with old tasks (sample-weighted, task bootstrap) by manuscript/figure_scripts/protocol_bands/pool_j1j2_03_8_t040_nov27.py → out/pool_nov27_j1j2_03_8 (old-only mode reproduces the 26 Nov t40 fit exactly). t ≤ 0.40 (58 xx / 69 zz tasks): (0,3π/4) 1.29(7) [paper 1.02(17), VMC 1.28], (0,π/2) 0.90(12) [0.84(21), VMC 1.40], (0,π/4) 0.17(21) unresolved, (π/2,π/2) 1.97(5) [2.31(39), VMC 1.93]; median sd 0.19 → 0.06 J; M soft 0.02(2). Preview manuscript/figures/preview_j1j2_03_8_t040_nov27.png. Re-pool after the 12 xx tasks + post 13100844 finish.
**2026-11-27 — 8×8 J2 = 0.3 pooled t ≤ 0.40: bootstrap / window / rank checks** (protocol_bands/sens_j1j2_03_8_nov27.py → out/pool_nov27_j1j2_03_8/sens_lines.csv, figures/preview_j1j2_03_8_sens_nov27.png): rank 2 = rank 3 = symmetric pencil within errors at t ≤ 0.40 for (π/2,π/2), (3π/4,π/4), X, (π,π/4), (π,3π/4), (π/4,π/4), (0,3π/4); window-stable 0.35→0.40 there. (0,π/2) still rising with window (0.42→0.73→0.90; methods 0.87–1.07; VMC 1.40) → window-limited; (0,π/4) drifts down 0.53→0.17, VMC 0.91 → unresolved. Strong X–M lines drift −0.04…−0.06 J from 0.35 to 0.40 (sd 0.01). xx/zz matched pool (MATCH=1) changes nothing.
**2026-11-27 — paper switched to t ≤ 0.40 for 8×8 J2 = 0.3 (user):** out/j1j2_03_8_lines.csv + poles tJ1.2 now hold the t ≤ 0.40 pool (tJ1.0 = t ≤ 0.35; S column kept from the old all-task pool; M = soft pole); old files in protocol_bands/out/bak_pre_t040_nov27/. Redrawn: main/fig_bands_j1j2, J1J2/fig_j1j2_03_sizes, appendix/fig_window_norm (staged). Text edits: manuscript/overleaf_upload/EDITS_j1j2_03_t040_nov27.md (E1–E19; VMC framed as qualitative guide). Re-pool + redraw after the 12 running xx tasks finish.
**2026-11-29 — bilayer 2×10×10 → t ≤ 0.35 (user):** interim pool (co-worker 1–48 + 101–148 copied 29 Nov; 21 xx / 75 zz tasks reach 0.35) via figure_scripts/bilayer_analysis/bilayer_10_iso035.py → out/poles/bil10iso035_*; paper_figures_main.py defaults to it (Fig. 4c,d + bilayer-sizes 2×10×10 redrawn). Median offset vs QMC +0.04 J (was +0.09 at t ≤ 0.30). Pending: 29 xx tasks of 13100947 (~30 h), wnorm job for the t = 0.35 norm; text edits in manuscript/overleaf_upload/EDITS_bilayer_t035_pending.md.

**2026-11-30 — bilayer 2×10×10 decision (user):** paper keeps the INTERIM t ≤ 0.35 figures uploaded 29 Nov (21 xx / 75 zz; fits in figure_scripts/protocol_bands/out/bak_bil035_interim_1129/). Re-pools (30/75, 30/30, 30/60, 30/15, xx/zz/both bootstraps + matrix pencil) did not fix Γ k_z=π (≈2.0 vs 2.31 at t ≤ 0.35; 2.2–2.3 at t ≤ 0.30) or (4π/5,4π/5,π) (two lines 1.0/2.0 J); only change the paper data if these get solved (t = 0.35 norm, rank 3, remaining 18 xx). Active out/poles/bil10iso035_* = 30/30 + zz-subset bootstrap. Text edits: manuscript/overleaf_upload/EDITS_bilayer_t035_interim_nov30.md.
**2026-11-30 (later) — paper bilayer pool = 21 xx / 21 zz (user):** matched task ids, BIL10_RES=paper/Nov26-result/bil10_pool035/results, NZZ=21 (10 500 samples per channel), t ≤ 0.35; fits out/bak_bil035_x21z21_1130/ = active out/poles/bil10iso035_*. Figures staged in manuscript/overleaf_upload/upload_figures_nov30/. Update again when all 48 xx tasks are in (matched 48/48). Edits: EDITS_bilayer_t035_interim_nov30.md.

## 2026-11-30 — 6×6 J1–J2, J2 = 0.5: better ground state, re-contracted with the stored W(t)

Why: against exact Lanczos (Ferrari & Becca 2018 Suppl. Fig. 5, digitized 30 Nov), the 6×6 PP-NQS signal has its spectral
centroid 0.1–0.2 J too high at (π,π/3), (0,π/3), (0,2π/3) (rank-1 σ ≤ 0.04 J): not window (synthetic exact signal fitted
the same way gives the exact lines to ~0.01 J), not truncation (w8 → w10 moves ≤ 0.02 J), not sampling. Suspect the state
(c8l4_pp: +0.170 %, ⟨S²⟩ 0.003, var/N 0.039, acceptance 0.11). W(t) does not depend on the state, so only training +
contraction are needed. Run from the package's `cluster/` folder on the cluster. Every command: DRY_RUN_SUBMIT=1 first.

### G0. Is the 6×6 w10 W(t) still on scratch? (scratch purges after 30 days)
```bash
B=/N/slate/$USER/PP-NQS/j1j2-projected/6x6_J20.5
WSRC=$(readlink -f $B/c8l4_pp/dyn_cut1e-6_w10/W 2>/dev/null); [ -d "$WSRC" ] || WSRC=/N/scratch/$USER/PP-NQS/j1j2-projected/6x6_J20.5/c8l4_pp/dyn_cut1e-6_w10/W
echo $WSRC; ls $WSRC | grep -c '^W_xtx'; ls $WSRC | grep -c '^W_ztz'; ls $WSRC | grep '_t7\.bin\|_t7\b' | head   # t7 = t 0.35
```
If it is gone: `STAGE=prop REUSE_W=0 RUN_TAG=pp J2S=0.5 RUNS="6:1e-6:10:0.35" ./submit_j1j2_projected_dynamics.sh` (480 GB, ≤ 96 h, Quartz), then G2 with the new W.

### G1. Train three candidate states (small jobs: 32–64 CPUs, 16–32 GB; Quartz or Big Red)
A — spin parity on, α = 8, warm start from the current state (as the 8×8 `pp_sp` recipe):
```bash
export INIT_FROM=/N/slate/$USER/PP-NQS/j1j2-projected/6x6_J20.5/c8l4_pp/rbm_j1j2_6x6_J2_0.5_proj_a8_l4
SIZES=6 J2S=0.5 PP=1 SPIN_PARITY=1 RUN_TAG=pp_sp NS=8000 ITERS=3000 ./submit_j1j2_projected_large.sh
unset INIT_FROM
```
B — α = 8 continued, twice the samples, persistent chains (acceptance was 0.11):
```bash
export INIT_FROM=/N/slate/$USER/PP-NQS/j1j2-projected/6x6_J20.5/c8l4_pp/rbm_j1j2_6x6_J2_0.5_proj_a8_l4
PERSIST_CHAINS=1 SIZES=6 J2S=0.5 PP=1 RUN_TAG=pp_pc NS=8000 ITERS=3000 ./submit_j1j2_projected_large.sh
unset INIT_FROM
```
C — α = 16 from scratch:
```bash
SIZES=6 J2S=0.5 PP=1 ALPHA=16 RUN_TAG=pp NS=8000 ITERS=3000 TRAIN_CPUS=64 TRAIN_MEM=32G SEGMENTS=2 TRAIN_TIME=24:00:00 ./submit_j1j2_projected_large.sh
```
Each ends with a check job (`check.txt`, 100k samples). Keep a state only if ΔE/|E| < +0.17 % (the current one) and
⟨S²⟩ < 0.01, with plain and robust energies agreeing. Progress: `tail -3 $B/c*_pp*/rbm_*.log.csv`.

### G2. Point the new states at the stored W(t) (no propagation), then contract (24 chunks × 2000 samples per channel)
```bash
B=/N/slate/$USER/PP-NQS/j1j2-projected/6x6_J20.5          # WSRC from G0
for T in c8l4_pp_sp c8l4_pp_pc; do mkdir -p $B/$T/dyn_cut1e-6_w10 && ln -sfn $WSRC $B/$T/dyn_cut1e-6_w10/W; done
# α = 16: the W file names carry the run label (…_a8_…), so link them under the a16 name
mkdir -p $B/c16l4_pp/dyn_cut1e-6_w10/W
for f in $WSRC/W_*_a8_*.bin $WSRC/DONE_*_a8; do [ -e "$f" ] && ln -sfn "$f" "$B/c16l4_pp/dyn_cut1e-6_w10/W/$(basename "$f" | sed 's/_a8_/_a16_/; s/_a8$/_a16/')"; done
ls $B/c16l4_pp/dyn_cut1e-6_w10/W | head -3

STAGE=contract RUN_TAG=pp_sp J2S=0.5 RUNS="6:1e-6:10:0.35" ./submit_j1j2_projected_dynamics.sh
STAGE=contract RUN_TAG=pp_pc J2S=0.5 RUNS="6:1e-6:10:0.35" ./submit_j1j2_projected_dynamics.sh
STAGE=contract RUN_TAG=pp ALPHA=16 J2S=0.5 RUNS="6:1e-6:10:0.35" ./submit_j1j2_projected_dynamics.sh
```
The contraction chains to each check job automatically (it waits for `<stem>.done`); a state that fails G1's check can
have its array cancelled before it starts (only these new arrays, nothing else). Each array: 2 channels × 24 tasks,
64 CPUs, 200 GB, 24 h.

### G3. Copy back and compare (local)
`results/*_combined.csv`, `results/geometry_*.csv`, `check.txt`, `rbm_*.log.csv` for each new folder. Locally:
`J205_6_RES=<results dir> TAG=j1j2_05_6_<tag> python3 figure_scripts/protocol_bands/pool_j1j2_05_6_t035.py`, then compare
rank-1 centroids and lowest lines with exact Lanczos (figures/J1J2/fig_j205_literature).

### G2 correction (2026-11-30, later) + old-state samples
W(t) checked on scratch (propagated on Quartz 10–11 Nov, jobs 12754731 / 12754732, saved to t = 0.40 = step 8; purge
≈ 10–11 Dec). Contract to t = 0.40. All α = 8 runs share the job name `pc_<obs>_6x6_J20.5_cut1e-6_w10_a8`, so every
α = 8 contraction after the first needs FORCE_SUBMIT=1 (otherwise it prints "already queued" and is not submitted).
```bash
STAGE=contract RUN_TAG=pp_sp J2S=0.5 RUNS="6:1e-6:10:0.40" ./submit_j1j2_projected_dynamics.sh
FORCE_SUBMIT=1 STAGE=contract RUN_TAG=pp_pc J2S=0.5 RUNS="6:1e-6:10:0.40" ./submit_j1j2_projected_dynamics.sh
STAGE=contract RUN_TAG=pp ALPHA=16 J2S=0.5 RUNS="6:1e-6:10:0.40" ./submit_j1j2_projected_dynamics.sh
# old state c8l4_pp: chunks 25-48 (new ids/seeds), t <= 0.40, baseline at the same window + 2x samples at t <= 0.35
FORCE_SUBMIT=1 REUSE_W=0 ARRAY=25-48 STAGE=contract RUN_TAG=pp J2S=0.5 RUNS="6:1e-6:10:0.40" ./submit_j1j2_projected_dynamics.sh
```

**2026-11-30 (evening) — G-runs probably unnecessary.** Rebuilding the exact 6×6 signal from the FULL Lanczos intensity
profile (not just its peaks) and fitting it with our rank-2 code on the same window gives X 0.93, (π,π/3) 0.94,
(π,2π/3) 0.88, M 0.52, (2π/3,π/3) 1.50, (0,π/3) 1.36 [1.20–1.52], (0,2π/3) 1.41–1.45; our w10 t ≤ 0.35 lines (0.91, 0.97,
0.88, 0.49, 1.49, 1.54(13), 1.42(18)) agree within errors, and |C(t)| and the first moment agree too. The earlier
"signal too high" came from a peak-only reconstruction. The 6×6 offsets from the exact peak positions are the short
window resolving broad spectra, not the state → the new-state trainings/contractions (G1/G2) are optional; user decides.

**2026-11-30 (night) — 6×6 J2 = 0.5, old state c8l4_pp, extra samples (submitted):**
- Quartz, t ≤ 0.35, 64 CPUs 200 GB: tasks 25–48 xtx 13213732, ztz 13213733, post 13213734 (running). Duplicate 16-CPU copy 13213808/09/10: cancel.
- Big Red, t ≤ 0.35, 64 CPUs 200 GB: tasks 49–72 xtx 9240796, ztz 9240797, post 9240798.
- Big Red, t ≤ 0.30, 32 CPUs 80 GB: tasks 173–272 xtx 9241996, ztz 9241997, post 9241998 (check MaxRSS of the first task; 69 GB expected).
- Quartz, t ≤ 0.30, tasks 73–172: not yet submitted (run from ~/file-transfer-NQS/cluster).
W(t) on scratch, propagated 10–11 Nov → purge ≈ 10 Dec. Afterwards: pool all tasks at t ≤ 0.30 (pool_j1j2_05_6_t035.py with TMAX
logic) and redraw fig_j205_6x6_sameway_t0.30 with the tighter errors.
