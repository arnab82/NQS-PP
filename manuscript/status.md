# Status: literature values and our results, per system and lattice size

Last updated: 2026-11-09. Update this file as results come in and push it with the results.

**Code changes (2026-11-09).**

- `code/train_projected.jl`, `code/projected.jl`: local-energy clipping (`ELOC_CLIP=k`; |E_loc − median| capped at
  k × mean|E_loc − median| in the minSR force and in the revert / best-state decisions; the logged E stays unclipped).
  Steps with |E| > 3 Σ|J| are reverted. ⟨S²⟩ < −0.5 counts as a spike, and the S² jump rule compares against the recent
  median (one ⟨S²⟩ = −174 had deadlocked the triangular 12×12 run). A resume falls back to `.sym` when `.cur` is
  truncated (bilayer 10×10 after the disk-quota failure). `INIT_SYM` from a smaller even L is embedded by minimum image,
  but does not work physically (6×6 → 10×10: E/N +0.54 at the first step), so every size starts cold. 4×4 square with
  clipping: 1.8 × 10⁻⁴ from exact, fidelity 0.9996. `test/run_tests.sh` passes.
- `code/check_projected.jl`: also prints robust energies (clipped mean, median of 20 means).
- `cluster-submission/cluster/`: `submit_square_projected.sh` (new; square C4v, ELOC_CLIP=5, new folder `c8l4_v2`);
  `RUN_TAG`, `INIT_FROM_OLD=1` and `ELOC_CLIP` in the J1–J2 / bilayer submit scripts; **w8 only** in the dynamics defaults;
  `dyn_lib.sh` stores W(t) on scratch, never deletes it in the post job, and reuses the untagged run's W for `RUN_TAG`
  runs; `move_w_to_scratch.sh` (new) moves existing W folders to scratch with symlinks.

**Trainer fix (2026-11-08).** The first cluster trainings of J1–J2 at 6×6 (J2 = 0.5), 8×8 and 10×10 stopped early. After a
revert, the trainer credited the next energy to the wrong parameters, so later reverts returned to a bad state; the
revert count also carried over between segments. Fixed in `code/train_projected.jl`: revert to the last parameters
that passed every check; SR damping raised after a revert; stop only after 30 reverts in a row; spike threshold 10.
4×4 J1–J2 with the fix: +0.33 %, fidelity 0.992. The affected runs were restarted.

**Conventions.**

- Energies are per site in S·S units. The code reports Pauli units, which are 4 × these numbers.
- Frequencies are in J.
- Every literature value was checked against the paper's text. The PDFs, BibTeX and notes are in `../paper/`.
- "Our SSE" means our own SSE QMC (`code/tools/sse_bilayer.jl`), not a literature value.

**Status marks.**

- **done**: result in hand.
- **running**: jobs on Big Red 200 or Quartz.
- **prepared**: scripts ready, not submitted.
- **—**: nothing yet.

How to fill in a cell: E/N as ΔE/|E| against the named reference, ⟨S²⟩, var/N, plus the band and correlation figure
(`code/plot_freq_momentum.py`).

## 1. Square Heisenberg

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | exact (our Lanczos) | done | done: PP-NQS vs exact dynamics and PP-DMRG (`local_4x4_checks/data/square_heisenberg/`) |
| 6 | exact −0.678872 (Schulz, Ziman & Poilblanc 1996, J2 = 0 row) | done: real α = 8, λ = 4 → 8: +0.12 %, ⟨S²⟩ 0.024 | done: 1e-6 + w8, zone boundary flat ≈ 2.48 J (rank 2, finite size); w6 window drift removed. Norm kept Σ\|c\|²: w6 0.959 vs w8 0.989 at t = 0.35. Damped rank-2 fits (γ ≥ 0): γ = 0 at every window, w6 drift remains |
| 8 | E/N −0.673487(4), S(π,π) 3.7939(2), C(L/2,L/2) 0.045867(5) (Sandvik 1997, SSE QMC, Table II) | done: complex α = 8, +0.16 % vs Sandvik 1997, ⟨S²⟩ 0.058, var/N 0.086 | **done (w8, 19 complete chunks × 10k, bootstrap):** rank-2 ω(X) = 2.394 → 2.417(9) J for t ≤ 0.25 → 0.4, weight 0.85; ω(π/2,π/2) = 2.586(2) J; **X dip resolved, ratio 0.934** (series, infinite lattice: 0.914, Zheng–Oitmaa–Hamer). w6 (10 chunks) drifts 2.31 → 2.04 J at X but matches w8 at (π/2,π/2); w4 fails. 14 of 64 w8 tasks failed on the disk quota. Figures `PP-Dynamics/NQS/heisenberg_sizes/s2_test/fig_heis8_*.png` |
| 10 | E/N −0.671549(4), S(π,π) 5.3124(3), C(L/2,L/2) 0.042851(6) (Sandvik 1997) | running (Quartz): C4v-projected complex α = 8, E/N −0.67100 at iteration 350, **+0.08 %** vs Sandvik 1997, ⟨S²⟩ ≈ 0.05. Old α = 4: +0.17 %, ⟨S²⟩ 1.21(13) | **old α = 4, w6, 4 × 20k (done):** ω(π,0) = 2.23(8) J (rank 2); (π/2,π/2) not on the grid |
| 12 | E/N −0.670685(5), S(π,π) 7.0780(7), C(L/2,L/2) 0.040873(9) (Sandvik 1997) | running (Quartz, restarted 2026-11-09 with ELOC_CLIP; the first restart had E ~ 1e15 spikes). Old α = 4: +0.16 %, ⟨S²⟩ 1.62(19) | **old α = 4, w6, 4 × 20k (done):** ω(π,0) = 2.14(3) J (rank 2); (π/2,π/2) two poles of equal weight, 2.29 and 2.91 J |
| 16 | E/N −0.669976(7) (Sandvik 1997) | running (Quartz, restarted 2026-11-09: ELOC_CLIP, 8000 samples, 128 CPUs). The first attempt was cancelled: E/N −0.03 after 64 iterations, acceptance 5 %, 9 min per iteration | — |
| ∞ | E/N −0.669437(5), m = 0.3070(3) (Sandvik 1997); ω(π,0) = 2.18(1) J, ω(π/2,π/2) = 2.385(1) J (Zheng, Oitmaa & Hamer 2005, series); ≈ 2.15 / 2.39 J (Sandvik & Singh 2001, QMC); S(k,ω) (Shao et al. 2017, QMC + SAC) | — | compare by the finite-size trend 6 → 8 → 10/12 |

## 2. Square bilayer, J⊥/J = 1

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | our SSE −0.8057014(80) | done: C4v-projected real α = 8: +0.052 %, ⟨S²⟩ 0.013; complex α = 8 ≈ SSE energy, ⟨S²⟩ ≈ 0 | — |
| 6 | our SSE: running (Quartz) | done: projected complex α = 8, λ = 4: E/N −0.791371, ⟨S²⟩ 0.033 | propagation running (1e-6 + w8, 220G: reaches t ≈ 0.35) |
| 8 | our SSE −0.7886298(75) | running: **+0.13 %** vs our SSE, ⟨S²⟩ 0.081 (check of the best state so far) | propagation running (1e-6 + w8, 220G: t ≈ 0.3) |
| 10 | our SSE −0.7874763 | restart: segments crashed on a checkpoint truncated by the disk quota (best state at iteration 275: +2.3 %, ⟨S²⟩ 0.82); resumes from `.sym` with the fixed trainer | propagation running (1e-6 + w8, 220G: t ≈ 0.3) |
| 12 | our SSE −0.7870264 | restart with lighter sampling (8000 samples, ⟨S²⟩ on 2000): 47 iterations took 13.5 h | propagation running (5e-6 + w8, t ≤ 0.4) |
| ∞ / QMC sizes | critical point J⊥/J = 2.52181(3) (Wang, Beach & Sandvik 2006); QMC + MaxEnt S(k,ω) at J⊥/J = 1 and 2, bond-operator and spin-wave theory (Lohöfer et al. 2015) | — | compare k_z = 0, π bands with Lohöfer et al. at J⊥/J = 1 |

## 3. Triangular Heisenberg

K is on the k-grid only for L divisible by 3, and M only for even L, so we use L = 6 and 12.

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | exact −0.5347197 (our Lanczos) | done: C6v-projected complex α = 4: +0.10 %, ⟨S²⟩ 0.004, fidelity 0.998. Plain α = 8 without projection: +3.04 %, fidelity 0.394 | done: within 0.013 J of the exact-state bands at all k; lowest lines 0.92 J (M), 1.04 J (¾K), 2.05 J (½M) |
| 6 (36 sites) | exact −0.5603734 (as quoted in Roth, Szabó & MacDonald 2023, Table III; −0.5604 in Capriotti et al. 1999); GCNN −0.560313(3), ⟨S²⟩ 0.0022 (Roth et al.); exact spectra (Bernu et al. 1994). To verify: same 36-site cluster as our 6×6 | done but **not good enough**: E/N −0.503632, **+10.1 %** vs exact, ⟨S²⟩ 0.31, var/N 0.70. **120° phase prior** (`PRIOR=120`, 2026-11-09; local energy exact to 4 × 10⁻¹⁴ with the prior): local α = 4, 300 iterations: +7.9 % with the prior vs +23.5 % without, but ⟨S²⟩ ≈ 3.9 and a plateau that λ = 8 does not move. Cluster test at α = 8, 2000 iterations (`c8l4_p120`) next | propagation queued (1e-6 + w8, 220G); contraction chained |
| 108 sites | GCNN −0.55315(3) (Roth et al.) | — | — |
| 12 (144 sites) | within the QMC sizes behind Capriotti's extrapolation (up to 144 sites) | stopped: E/N −0.204 at iteration 310 (barely learning), then deadlocked on a noisy ⟨S²⟩ (fixed in the trainer). Waits for the 6×6 ansatz fix | propagation queued (1e-6 + w6; 2e-6 + w8 at 220G); contraction chained |
| ∞ | −0.5458(1), m = 0.205(10) (Capriotti, Trumper & Sorella 1999); m = 0.205(15) (White & Chernyshev 2007); roton minima at M (Zheng et al. 2006, series); magnon decay (Chernyshev & Zhitomirsky 2009); S(k,ω) from VMC (Ferrari & Becca 2019) and MPS (Verresen et al. 2019; Drescher et al. 2023) | — | — |

## 4. J1–J2 square, J2 = 0.2

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | exact −0.619874 (Schulz et al. 1996) | done (earlier complex RBM) | done: exact vs PP-NQS bands (`local_4x4_checks/data/j1j2_J2_0.2/`) |
| 6 | exact −0.599046 (Schulz et al.; same in Choo, Neupert & Carleo 2019); CNN −0.59895(1) (Choo et al.) | **done**: projected complex α = 8, λ = 4: E/N −0.598736(21), **+0.052 %** vs exact, ⟨S²⟩ 0.011(2) (independent check, 100k samples) | propagation done (1e-6 + w8, t ≤ 0.4); contraction submitted |
| 8 | — | **done**: E/N −0.593210(28), ⟨S²⟩ 0.052(5), var/N 0.079 (independent check, 100k samples) | propagation running (1e-6 + w8, 220G on Big Red 200) |
| 10, 12 | — | 10: running, iteration 2203; best state so far E/N −0.591906, ⟨S²⟩ 0.070. 12: running, iteration 884, ⟨S²⟩ 0.15 | 10: propagation done (1e-6 + w6; 2e-6 + w8 to t = 0.4, 139M strings, 37 GB); 12: w6 done, 2e-6 + w8 running |
| 40 sites | exact diagonalization (Richter & Schulenburg 2010); not an L×L cluster | — | — |
| ∞ | series (Sushkov, Oitmaa & Zheng 2001); VMC S(k,ω) (Ferrari & Becca 2018) | — | — |

## 5. J1–J2 square, J2 = 0.5

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | exact −0.528620 (Schulz et al. 1996) | done: C4v-projected complex α = 4: +0.28 %, fidelity 0.990, ⟨S²⟩ 0.007. Plain α = 8: +0.72 % | done: within 0.01 J of the exact-state bands except the broad (π/2, 0) |
| 6 | exact −0.503810 (Schulz et al.); CNN −0.50185(1) (Choo et al. 2019) | training ended at E/N −0.498188 (+1.1 %, ⟨S²⟩ 0.054), but the saved state **fails** the check (+6.6 %, var/N 68, ⟨S²⟩ 1.0 ± 1.3: heavy-tailed local energies). Continued from the last checkpoint with ELOC_CLIP (`c8l4_v2`) | propagation running (1e-6 + w8) |
| 8 | VMC + 1 Lanczos step −0.49855(1) (Hu, Becca, Parola & Sorella 2013) | training ended at E/N −0.489853 (⟨S²⟩ 0.12); the saved state fails the check (var/N 15.6, ⟨S²⟩ 0.60). Continued with ELOC_CLIP (`c8l4_v2`) | propagation running (1e-6 + w8) |
| 10 | −0.497629(1) RBM + pair product (Nomura & Imada 2021); −0.497437(7), ⟨S²⟩ 0.038, GCNN (Roth et al. 2023); −0.49718(1) VMC + 1 Lanczos step (Hu et al. 2013) | iteration 2285: E/N −0.487855, +1.96 % vs Nomura & Imada, ⟨S²⟩ 0.24; continued with ELOC_CLIP (`c8l4_v2`). If the v2 runs stay at +1–2 %: α = 16 or a better sign prior | 1e-6 + w6 done; 2e-6 + w8 running |
| 12 | — | iteration 836, ⟨S²⟩ 0.38; continued with ELOC_CLIP (`c8l4_v2`) | propagation running |
| ∞ | ≈ −0.4968 (Gong et al. 2014, DMRG); S(k,ω) (Ferrari & Becca 2018) | — | — |

**Old α = 4 square-Heisenberg runs (8–12), analysed 2026-11-08.** These states are not singlets: ⟨S²⟩ grows with L,
and they order in the xy plane (S^zz(π,π) ≈ 2.6 at every L, while S^xx(π,π) grows). Only the rotation average
C_iso = (2C^xx + C^zz)/3 is physical. That average matches Sandvik 1997 to within 0–4 % in S(π,π) and C(L/2,L/2). At
M, the ω ≈ 0.07–0.18 J weight scales as 1/N, i.e. the finite-size tower of states. The figures are in
`PP-Dynamics/NQS-PP-results/analysis_2026-11-08/heisenberg/`.

## Extra: 2D TFIM at g = 3.044 (not one of the five systems)

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 8–24 | CNN E, var, S(0), Γ gap (Mendes-Santos, Schmitt & Heyl 2023, Zenodo data) | done: E/N below the CNN at every common L, var/N 6–9× smaller | done: Γ rank 1, t ≤ 0.5 |
| 20, retrained | CNN −3.234049, S(0) 21.80 | done: 1500 iterations, E/N −3.234076, var/N 5.2e-5, S(0) 22.09(18) on the critical scaling | done: w6 (24 × 20k) vs w8 (8 × 20k, same seeds): band shift ≤ 0.1 % for t ≤ 0.5 (+0.0005(3) Γ, +0.006(1) X, +0.009(1) M); Γ pole 0.239(5) vs ⟨ω⟩ = 0.247 |
| 30 | — | α = 4, 2000 iterations: E/N −3.233961, on the 1/L³ trend; **S(0) = 25.1(2), only 78 % of the critical scaling A·L^(1−η) (32.1)**: long-range correlations not converged | done (24 × 20k, w6, t ≤ 0.5): single-mode band, X 6.92(3), (π/2,π/2) 6.54(1), M 9.77(2), v ≈ 3.5. The Γ pole 0.207(6) is not usable: z = 1 predicts about 0.146, and the small S(0) inflates the sum-rule centroid to 0.218. **Rerun:** the energy is flat along a uniform Jastrow (S(0) 26 vs 34 at equal E/N), so the Jastrow is fixed at v = 8e-6 and only the filters train; trained (S(0) 36 → 28–31 during training), check and 24 chunks running |

## Where the direct comparisons are

- **Exact energies:** 6×6 for both J1–J2 points and for triangular.
- **Several methods at one size:** 10×10 J1–J2 at J2 = 0.5.
- **Our SSE references:** the bilayer at L = 4, 8, 10, 12 (6 is running).
- **Bands:** the published spectra are infinite-size results (series, QMC + SAC, VMC, MPS) or QMC at their own sizes, so
  we compare the trend with L.

## Open checks

- The 36-site triangular cluster of Bernu et al. 1994 against our 6×6 rhombus.
- The journal reference of Zheng, Oitmaa & Hamer 2005 (arXiv cond-mat/0412184).
- The 6×6 bilayer SSE energy, to be added to `submit_bilayer_projected_large.sh` (`E_REF6`).
- J1–J2 J2 = 0.5: whether the `c8l4_v2` states pass the robust check, or the ansatz (α, sign prior) is the limit.
- Triangular: a better ansatz on 6×6 before 12×12.
