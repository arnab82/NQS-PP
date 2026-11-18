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
