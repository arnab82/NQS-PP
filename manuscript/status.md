# Status: literature values and our results, per system and lattice size

Last updated: 2026-11-14. Update this file as results come in and push it with the results.

## Update 2026-11-14

**Energy reference (user, 2026-11-16).** All 8×8 J1–J2 energies are quoted against Nomura & Imada 2021 (Table I):
J2 = 0.45 −2.045324, 0.5 −1.995544, 0.55 −1.955280 (Pauli per site). The 8×8 J2 = 0.5 check script used Hu et al. 2013
(−1.994200) until 16 Nov; percentages from it are ~0.07 % lower than vs Nomura & Imada (12 Nov state: +1.90 % → +1.97 %).

**Scope.** We finish everything up to 8×8; 10×10 (and larger) is in the hand-off package and no longer tracked here.

**Band protocol (agreed 2026-11-13).** First (lowest) pole only. Main window t·J ≈ 1.0 (t ≤ 0.25, 6 time points),
checked at t·J ≈ 1.2 (t ≤ 0.30); no longer windows. A window counts only if the operator keeps its Hilbert–Schmidt norm
(retained Σ|c|² ≥ 98 %, set by the user 2026-11-14; all operators pass at t·J 1.0 and 1.2 — bilayer 98.27 % at 1.2 is the lowest). New propagations log the norm (`norm`, `norm_at_cap` in `propagate_*.csv`);
older operators need the one-off norm sweep (`cluster/w_norm.jl`, not yet run). Wider error bars → more contraction
tasks, not longer times. Error bars: task bootstrap (whole array tasks resampled). Propagation cost to t·J = 1.0 is
≤ 1.9 h for every run up to 8×8 w10 (≤ 7.8 h to 1.2; 25–55 h to the old t = 0.35–0.5 ends).

| # | System | 6×6 | 8×8 | Still to do |
|---|---|---|---|---|
| 1 | Square Heisenberg | done, kept as is (user 2026-11-14; `s2_test/fig_compare6.png`, `fig_heatmaps6_w6_w8.png`) | done (X dip ratio 0.934 vs series 0.914); PP-QMC test run (1 × 500 samples) agrees with PP-NQS within ≤ 1.7σ | PP-QMC full run (C3 in `TO_RUN.md`) |
| 2 | Bilayer J⊥ = J | done vs Lohöfer et al. 2015 | **done 2026-11-14** vs Lohöfer et al. 2015 (row below) | — |
| 3 | Shastry–Sutherland | contractions complete (t ≤ 0.4); long runs to t = 2 at 0.63 | contractions complete (16 tasks/channel) | 8×8 bands with task bootstrap; multi-line momenta under the first-pole protocol (see §3) |
| 4 | J1–J2 J2 = 0.2 | done | done (task bootstrap, sizes 6–12 figure) | — |
| 5 | J1–J2 J2 = 0.5 | **final** (row below) | `pp_sp` snapshot `c8l4_pp_sp1114` taken; check running (9031719) | 8×8 contraction after the check; J2 = 0.45 / 0.55 |

**8×8 J1–J2 training, two energy levels (2026-11-14).** Before 13 Nov the sampled energy jumped between two levels
4 apart in total Pauli energy (E/N ≈ −1.951 vs −1.885 at J2 = 0.5; ⟨S²⟩ 0.1 vs 0.6). The jumps stop exactly at the
13 Nov restarts with the sampler fix (16 chains, 100 burn-in sweeps): `c8l4_pp` at iteration 2225, `pp_sp` 0.5 at 825,
`pp_sp` 0.45 at 1750 (`PP-Dynamics/NQS/j1j2_analysis/fig_8x8_training_modes.png`). Open: the independent check of
`c8l4_pp` (≥ 32 chains, 200 burn-in) still lands on the high level (E/N −1.7575, clipped −1.8853, ⟨S²⟩ 1.85).
Long-chain tests (64 chains, 3000 burn-in) on `c8l4_pp` and the three `pp_sp` states are running (`mixtest/`).
`c8l4_pp` is dropped for the dynamics (its w10 contraction cancelled at t ≤ 0.20); `pp_sp` is the 8×8 state.

**PP-QMC (2026-11-11).** For the sign-free models the saved W(t) is contracted with a valence-bond projector QMC
ground state (`code/qmc/vb_pp_qmc.jl`, `code/cluster/pp_qmc_contract.jl`, `submit_pp_qmc.sh`).
- Sampler: loop updates (Sandvik & Evertz 2010). 4×4, 40k samples: S(M) and E/N within ≈ 1σ of exact for m = 10–40 N.
  The earlier single-bond Metropolis sampler gave correlated samples (S(M) 2 % low) and is no longer used.
- Kernel `contract_vb_fast!`: closed form per string and configuration (O(Pauli weight) bit operations); equals the
  loop-walking kernel to 2e-15 (`code/qmc/test_fast_kernel_4x4.jl`, now in `test/run_tests.sh`), 100–200× faster on
  4×4. The first Big Red probe (old kernel, bilayer 6×6) needed 2220 s for t = 0.2 with 50 samples.
- 4×4 vs the exact contraction of the same W(t), 8000 samples: max |Δ| 0.009–0.011, rms 0.67–0.92σ.
- Bilayer 6×6×2 probe with the fast kernel: to rerun on Big Red (`PROBE=1 ./submit_pp_qmc.sh`).
- Cost vs CAMPS-PP (8×8 square): ≈ 60 h (40 h DMRG + 20 h contraction) vs ≈ 1.5 h for PP-NQS (README, "Cost").

**Changes 2026-11-10/11.**

- **System 3 is now Shastry–Sutherland** (J′/J = 0.63 dimer, 0.72 plaquette, 0.80 Néel), replacing the triangular
  Heisenberg model, which a one-layer RBM cannot represent at 6×6 (section "Dropped: triangular" below).
- **Point group with glides** (`code/projected.jl`): the symmetry search also tries a point operation followed by half a
  cell translation, stores coset representatives modulo cell translations, and accepts the set only if closed and
  strictly larger. Shastry–Sutherland gets the full p4g (|G| = 8); every other lattice is unchanged. Symmetries must also
  preserve the bond couplings (`columnar_dimer` had included operations that swap J1 and J2 bonds). `PG_GLIDES=0`
  reproduces the old group for states trained before.
- **Spin-parity projection** (`SPIN_PARITY=±1`, Nomura & Imada 2021): ψ(gσ) ± ψ(−gσ) as |G| extra terms; saved as
  `<stem>.spinparity`, read by the check, dump, dynamics and cluster contraction scripts. `test/test_spin_parity.jl`:
  exact to 1e-13 on Shastry–Sutherland and J1–J2 × pair product (ratios, updates, ⟨H⟩, ⟨S²⟩, both contraction kernels).
  Redundant for a bias-free RBM; with the pair product, 4×4 J2 = 0.5: +0.68 % → +0.32 %.
- **Bond moves** in the sampler (`BOND_MOVES=p`): swap the two spins of a random bond. Needed for dimer and plaquette
  states (acceptance 0.07 without). Unbiased (16-site check).
- **Exact dimer initialisation** (`INIT_DIMER=1`): the dimer-singlet product as an RBM, exact (E/N = −1.5, var 0); the
  projection irrep is read off the state (36 sites: χ(C4) = −1).
- **Exact-dimer contraction** (`code/cluster/dimer_pp_exact.jl`): W(t) contracted with the exact dimer product, no
  sampling, any size. A helper call inside its loop was miscompiled on Julia 1.11.7 (wrong results unless a print was
  present); written inline, it agrees with dense contraction to 1e-15 and with exact dynamics to 1.7e-6 (t = 0.2).
- **Pair product near det F = 0** (`code/pairproduct.jl`, `code/projected.jl`): the exchange ratio no longer divides by
  an intermediate that is zero for d-wave pairing; the inverse update refactorises when it would pass a singular
  intermediate; terms with singular F are recomputed, not updated; ψ_P = 0 (not NaN) when every term is singular. Found by
  the Big Red smoke test. A noise-free d-wave pair product remains ill-conditioned everywhere (opt-in test cases); real
  runs start with noise 0.05.
- **Long-range Jastrow** for the projected RBM (`JASTROW=1`): exact (1e-10), no gain on triangular 6×6.
- **Anisotropic triangular lattice and J′ paths** (`triangular_aniso`, `code/train_jp_path.sh`): work on 4×4 (+0.11 %),
  fail on 6×4 through a level crossing (see "Dropped: triangular").
- **DMRG references** (`code/tools/dmrg_lattice.jl`, ITensors): any lattice of `lattices.jl`; 6×6 Shastry–Sutherland.
- **Cluster package** `NQS-PP-cluster-package-2026-11-10` (zip in the workspace): `submit_ss_projected_{large,dynamics}.sh`,
  `place_states.sh`, the 6×6 Shastry–Sutherland states, `RUN_PLAN_2026-11-10.md`; `SPIN_PARITY` in
  `submit_j1j2_projected_large.sh`; `BOND_MOVES` in `pp_nqs_fused.jl`. On Big Red as `~/NQS-PP-pkg-1110`.
- **TFIM 30×30 rerun** post-processed locally (the cluster post job lacked `pandas`).
- Training knobs table: `manuscript/training_knobs.tex`.

**Code changes (2026-11-09, evening).**

- **RBM × pair product in the dynamics.** `code/pairproduct.jl` has `pp_ratio_flip`: the ratio det F′/det F for any
  S^z-conserving flip set, from a rank-2a matrix-determinant-lemma update of the stored F⁻¹ with exact fermion-ordering
  signs. An allocation-free version uses the `PPWork` workspace. It agrees with the direct `pp_ratio_general` to 5e-13
  (6×6, 8×8).
  - Both fast projected kernels (`corr_sites_xx!`, `corr_sites_zz!` in `code/projected.jl`) multiply every flip-group
    term by this ratio.
  - `code/cluster/pp_nqs_fused.jl` loads `<stem>.pp` and switches the Marshall prior off when `<stem>.ppmeta` says
    `MARSHALL=0`. Only the fast projected path is supported.
  - `test/test_pp_contraction_4x4.jl`: the per-configuration kernel estimate equals a brute-force sum over the same
    W(t) on the exact state vector to 1e-14 (xx and zz, t = 0.05 and 0.1, up to 485k strings, with and without the
    pair product).
  - Cost per sample: 1.37× the plain RBM on 6×6, 1.48× on 8×8.
  - `estimate_corr_projected_fast` takes optional per-configuration weights, for exact tests.
- **Training.** `INIT_PP` warm-starts the pair-product parameters together with `INIT_SYM`. `PP_SINGLET=1` keeps
  f(x,y) = f(y,x) through training, so the pair product is an exact singlet. It is **off by default**: 4×4 J2 = 0.5
  gave +5.2 % vs +0.68 % unconstrained (`failed_approaches/plaquette_frame/README.md`).
- **Submit scripts.**
  - `submit_j1j2_projected_large.sh`: `PP=1` (folder `c8l4_pp`, `MARSHALL=0`) and `INIT_FROM=<stem>` (warm start from
    another coupling, e.g. J2 = 0.45 → 0.5).
  - `submit_j1j2_projected_dynamics.sh`: settings for w10, and the t = 0.6 recipe.
  - `dyn_lib.sh`: `REUSE_W=0` makes a run propagate its own W(t) instead of reusing the untagged run's. W labels do
    not contain t_max, and propagation is not resumable.
- **`move_w_to_scratch.sh` bug fix** (see the incident below).
- **Hand-off.** `cluster-submission/RUN_J1J2_PAIRPRODUCT.md` and `cluster-submission/smoke_test/test_pp_contraction_4x4.jl`.
- **New helper.** `code/dump_projected.jl` writes the exact state vector of a trained projected (× pair-product) state
  for N ≤ 20.
- **Failed approach kept for the record.** The RBM in the vDBF plaquette frame (Shrikhande et al., PRX Quantum 7,
  043022 (2026)) is in `failed_approaches/plaquette_frame/`, with the evidence.

**Incident: lost W(t) (found 2026-11-09).** `move_w_to_scratch.sh` first moved finished steps of running propagations
one file at a time, leaving per-file links on Slate. Later it moved the whole folder with `rsync -a`, which copied
those links over the real scratch files, so they became links to themselves. Five runs lost their early steps:
- bilayer 8×8 (1e-6 + w8, t0–t6);
- bilayer 12×12 (5e-6 + w8);
- J1–J2 8×8 and 10×10 at J2 = 0.5 (c8l4);
- triangular 6×6 (c8l4).

All 20 bilayer 8×8 contraction chunks had failed on it, and the combine wrote empty files. The mover now deletes
per-file links before a folder move and uses `--no-links`; this was tested on a simulated folder. The broken files were
removed, and bilayer 8×8, bilayer 12×12 and triangular 6×6 were re-propagated. The J1–J2 c8l4 W(t) belonged to failed
states and is not needed. Check for the same problem with
`find /N/scratch/$USER/PP-NQS -type l -name 'W_*.bin'`, which should print nothing.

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
| 12 | E/N −0.670685(5), S(π,π) 7.0780(7), C(L/2,L/2) 0.040873(9) (Sandvik 1997) | running (Quartz, `c8l4_v2`): iteration 592 (2026-11-10), E/N −0.669278, **+0.21 %**, ⟨S²⟩ 0.10; stage 1 of 4 (2-day stages). Old α = 4: +0.16 %, ⟨S²⟩ 1.62(19) | **old α = 4, w6, 4 × 20k (done):** ω(π,0) = 2.14(3) J (rank 2); (π/2,π/2) two poles of equal weight, 2.29 and 2.91 J |
| 16 | E/N −0.669976(7) (Sandvik 1997) | running (Quartz, `c8l4_v2`, stage 1 of 5): iteration ≈ 810, E/N ≈ −0.6676, ⟨S²⟩ jumped 0.25 → 4.8 at iteration 810; the revert rule caught it (26 reverts, step at its floor). Watch for 30 reverts in a row | — |
| ∞ | E/N −0.669437(5), m = 0.3070(3) (Sandvik 1997); ω(π,0) = 2.18(1) J, ω(π/2,π/2) = 2.385(1) J (Zheng, Oitmaa & Hamer 2005, series); ≈ 2.15 / 2.39 J (Sandvik & Singh 2001, QMC); S(k,ω) (Shao et al. 2017, QMC + SAC) | — | compare by the finite-size trend 6 → 8 → 10/12 |

## 2. Square bilayer, J⊥/J = 1

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | our SSE −0.8057014(80) | done: C4v-projected real α = 8: +0.052 %, ⟨S²⟩ 0.013; complex α = 8 ≈ SSE energy, ⟨S²⟩ ≈ 0 | — |
| 6 | our SSE −0.7918724(60) (4 runs) | done: projected complex α = 8, λ = 4: E/N −0.791371, ⟨S²⟩ 0.033 | **done (1e-6 + w8, t ≤ 0.3):** vs Lohöfer et al. 2015 (QMC 2×20×20, digitized Fig. 3): C₊ gap at (π,π) 2.43 vs 2.34 J, C₊ (π,0) 2.91 vs 2.83 J, C₋ (π,0) 2.75 vs 2.87 J, C₋ (0,0,π) 2.42 vs 2.31 J; S(k) profiles close; S(Q)/N 0.06755(10) vs our SSE 0.06719(12). Figures `PP-Dynamics/NQS/bilayer_analysis/fig_bilayer_c8l4_6_*.png`. PP-QMC on the same W(t): probe pending |
| 8 | our SSE −0.7886298(75) | **done** (2000 iterations): **+0.110 %** vs our SSE (robust +0.110 / +0.108 %), ⟨S²⟩ 0.097, var/N 0.10 | **done (2026-11-14; 1e-6 + w8, 13 tasks × 500 samples per channel, task bootstrap; the combine wrote empty files, so the task files are pooled):** t·J ≤ 1.0 vs Lohöfer et al. 2015: C₊ (π,π) 2.63(31) vs 2.34 J, C₊ (π,0) 2.81(43) vs ≈ 2.80 J, C₋ (π,0) 3.10(43) vs 2.87 J, C₋ (0,0,π) 2.39(34) vs 2.31 J; C₋ (π,π) 0.60(30) at t·J ≤ 1.0, 0.08(14) at ≤ 1.2 (QMC ≈ 0.04, Goldstone). t·J 1.0 and 1.2 agree within 1.6σ at every momentum; S(k) profiles follow the QMC. Figures `PP-Dynamics/NQS/bilayer_analysis/fig_bilayer_c8l4_8_*.png` |
| 10 | our SSE −0.7874763 | running (Big Red, stage 1 of 3): iteration 1055, E/N −0.786583, **+0.113 %**, ⟨S²⟩ 0.22 (its `check.txt`, +2.3 %, is from an earlier state) | the 1e-6 + w8 propagation ran out of memory on Big Red after t = 0.30 (127 GB); the queued contraction (16 tasks) will use t ≤ 0.30. Re-propagation to t = 0.35 on Quartz (480 GB) **to submit** (deterministic: rewrites t ≤ 0.30 identically) |
| 12 | our SSE −0.7870264 | **dropped (2026-11-11): the bilayer stops at 10×10.** Jobs already on Big Red are left running (possible later use), no new 12×12 runs; training had reached iteration 521 (+1.44 %, ⟨S²⟩ 0.43) | — |
| ∞ / QMC sizes | critical point J⊥/J = 2.52181(3) (Wang, Beach & Sandvik 2006); QMC + MaxEnt S(k,ω) at J⊥/J = 1 and 2, bond-operator and spin-wave theory (Lohöfer et al. 2015) | — | compare k_z = 0, π bands with Lohöfer et al. at J⊥/J = 1 |

## 3. Shastry–Sutherland (dimer J = 1, nearest-neighbour J′)

L×L sites, LX = LY = L/2 cells of 2×2 sites. Complex α = 4, λ = 4, full p4g projection (|G| = 8), bond moves p = 0.5,
trivial irrep (0.72, 0.80) or the dimer product's irrep (0.63). Energies in Pauli units (4 × S·S).

| L | Literature / reference | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 (16 sites) | exact (our Lanczos): −1.5 (0.63), −1.640689 (0.72), −1.856443 (0.80); dimer product exact for J′ ≤ 0.63 on this cluster (overlap 1.0000), plaquette/Néel above 0.68 | done: +0.008 % (0.63, fidelity 0.9995), +0.07 % (0.72, p4g, fidelity 0.9966; +0.15 % with the 4-operation group), +0.08 % (0.80, fidelity 0.998) | done, vs exact dynamics of the exact state (4 sources, t ≤ 1): 0.63 flat triplon lines 0.61 J and 1.60 J, lowest line within 0.007 J; 0.72 0.50 J at M up to ≈ 1.1 J, within 0.024 J (0.08 J at t ≤ 0.3); 0.80 0.54 J at M up to ≈ 1.35 J, within 0.016 J (0.04 J at t ≤ 0.3). Figures `local_4x4_checks/figures/ss_4x4*_{freq_momentum,correlations}.png` |
| 6 (36 sites) | 0.63: exact −1.5 (dimer product). 0.72 / 0.80: our DMRG on the same torus, bond dimension 1500 (upper bounds; square check J = 0 is 0.083 % above exact −2.715488): −1.5971561 / −1.8018352 | 0.63: **exact dimer state** (E/N −1.500000, var 0, irrep (1,1,1,1,−1,−1,−1,−1)); a cold start in the right sector with bond moves reaches +0.48 %. 0.80: **E/N −1.7949(7)** (independent check, 6000 samples), ⟨S²⟩ 0.03, **0.38 % above DMRG**; α = 8 no better. 0.72: 4-operation run 0.89 % above DMRG; p4g run on Big Red (package). Sector at 36 sites: trivial for 0.72 and 0.80 (0.14–0.17 per site below the dimer sector) | Big Red (2026-11-11): 1e-6 + w8 to t = 0.4, 24 × 1000 samples; exact-dimer contraction at 0.63 (two jobs, x and z) |
| 8, 10 | 0.63: exact −1.5 | Big Red: 0.63 written exactly; 0.72 and 0.80 trained (8: 2 × 24 h, 10: 2 × 48 h) | Big Red: 1e-6 + w8 (8), 2e-6 + w8 (10), t ≤ 0.4; contraction chained to the checks; exact-dimer contraction at 0.63 |
| ∞ | phase diagram (Corboz & Mila 2013, to verify); triplon dispersion and bound states (Miyahara & Ueda 2003, to verify); SrCu₂(BO₃)₂ J′/J ≈ 0.63 (to verify); plaquette phase under pressure (Zayed et al. 2017, to verify) | — | — |

Training lessons (2026-11-10): wrong irrep → +5.9 % at 36 sites (0.63); without bond moves dimer-like states stall
(acceptance 0.07, +1.76 %); the pair product with the square-lattice d-wave start fails (+10 % on 16 sites, 0.72);
the dimer start is a zero-gradient trap at 0.72 (it is an exact excited state there); spin parity is redundant.

## 4. J1–J2 square, J2 = 0.2

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | exact −0.619874 (Schulz et al. 1996) | done (earlier complex RBM) | done: exact vs PP-NQS bands (`local_4x4_checks/data/j1j2_J2_0.2/`) |
| 6 | exact −0.599046 (Schulz et al.; same in Choo, Neupert & Carleo 2019); CNN −0.59895(1) (Choo et al.) | **done**: projected complex α = 8, λ = 4: E/N −0.598736(21), **+0.052 %** vs exact, ⟨S²⟩ 0.011(2) (independent check, 100k samples) | propagation done (1e-6 + w8, t ≤ 0.4); contraction submitted |
| 8 | — | **done**: E/N −0.593210(28), ⟨S²⟩ 0.052(5), var/N 0.079 (independent check, 100k samples) | **done, under-sampled**: 18 × 500 = 9k samples. M = 0.18 J (same as the old α = 4 state); X = 1.28 ± 0.25 J vs 1.63 ± 0.05 J for the old α = 4 state at 80k samples (1.4σ; the X fit drifts by 1.2 J with the window). The C4v-projected map is symmetric over the full zone, and the magnon lies 0.4–0.6 J above bare LSW except near X. Extra chunks (tasks 70–72) and their post job finished on Big Red (2026-11-10): **copy and redo the X comparison** |
| 10, 12 | — | 10: **done** (3000 iterations), E/N −0.592035, ⟨S²⟩ 0.087 (check). 12: running (Big Red, stage 1 of 4), iteration 2602, E/N −0.590513, ⟨S²⟩ 0.16 | 10: contraction (2e-6 + w8) running, post queued; 12: 2e-6 + w8 contraction queued after the training check |
| 40 sites | exact diagonalization (Richter & Schulenburg 2010); not an L×L cluster | — | — |
| ∞ | series (Sushkov, Oitmaa & Zheng 2001); VMC S(k,ω) (Ferrari & Becca 2018) | — | — |

## 5. J1–J2 square, J2 = 0.5

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | exact −0.528620 (Schulz et al. 1996) | done: C4v-projected complex α = 4: +0.28 %, fidelity 0.990, ⟨S²⟩ 0.007. Plain α = 8: +0.72 % | done: within 0.01 J of the exact-state bands except the broad (π/2, 0) |
| 6 | exact −0.503810 (Schulz et al.); CNN −0.50185(1) (Choo et al. 2019); exact Lanczos S(q,ω): Ferrari & Becca 2018, Suppl. Fig. 5 (read off the figure: 0.78 J and 1.33 J at (π,0), 0.50 J at (π,π), 1.45 J at (2π/3,π/3)) | **RBM × pair product (C4v, α = 8, λ = 4, no Marshall prior, `c8l4_pp`): E/N −0.502952, +0.170 % vs exact, ⟨S²⟩ 0.0030, var/N 0.039, robust +0.172 / +0.179 % — passes.** C4v only (`c8l4`): fails (+6.6 %, var/N 68, ⟨S²⟩ 1.0). C4v only: α = 16 +0.95 %, α = 32 +0.92 % (both fail). **Spin parity**: warm start from the pair-product state, 600 iterations here, no gain so far (≈ +0.17 % both ways; the state is already a near-singlet); cold starts with and without on Big Red (`c8l4_pp_sp`) | **Final (2026-11-14), pair-product state, w10 (1e-6), 24 xtx + 18 ztz tasks to t = 0.35, C_iso, PSD-Prony rank 2, task bootstrap; lowest line at t·J ≤ 1.0 / check 1.2:** M 0.49 [0.46–0.53] / 0.50 J (Lanczos 0.50); X 0.84 [0.72–0.97] / 0.89 J (Lanczos 0.78); (2π/3,π/3) 1.39 [1.17–1.50] / 1.47 J (Lanczos 1.45); (π,π/3) 1.01 / 1.00; (π,2π/3) 0.91 / 0.89; (2π/3,2π/3) 1.42 / 1.44 J. w8 departs from w10 by > 2σ only from t·J = 1.2 (M, (2π/3,2π/3)). Norm rule pending (norm sweep). Figure `PP-Dynamics/NQS/j1j2_analysis/fig_j1j2_05_pp_6x6_windows.png`. Earlier: `c8l4` (failed state) dynamics unusable: C(r = 1, t = 0.2) = −12 ± 12. Old α = 4 state (⟨S²⟩ 0.49): X = 0.74 ± 0.13 J vs Lanczos 0.78 J, but at M 54 % of the weight sits at ω < 0 (spin contamination). **Pair-product state** (Quartz, 2026-11-10): w8 propagation at t = 0.45 after 21.6 h (0.85 × 10⁹ strings, 172 GB, growth per step falling 2.1 → 1.3×), t = 0.6 expected 12 Nov; w10 at t = 0.35 (1.12 × 10⁹, 204 GB), likely stops near t ≈ 0.4–0.45 on memory; contraction (4 × 24 tasks) chained (afterany: uses whatever t was reached) |
| 8 | −0.498886(1) RBM + pair product (Nomura & Imada 2021, Table I; −0.498460(6) with a 4×4 sublattice f); −0.49896348 (VarBench, Wu et al. 2024, lowest V-score); −0.49855(1) VMC + 1 Lanczos step (Hu, Becca, Parola & Sorella 2013) | C4v only fails (`c8l4`: var/N 15.6, ⟨S²⟩ 0.60; `c16l4_a16`: +13.4 %, ⟨S²⟩ 1.76). **RBM × pair product (`c8l4_pp`)**: stage 1 hit its 24 h limit at iteration 1437, E/N −0.487235 (**+2.3 %** vs Nomura & Imada), ⟨S²⟩ 0.10; stage 2 running, check `jc_8_0.5_pp` after it. With spin parity (`c8l4_pp_sp`): Big Red | old α = 4 state (⟨S²⟩ 0.82): 52 % of the weight at ω < 0 at M; elsewhere the extraction converges. Pair-product state: w8 propagation at t = 0.40 (0.72 × 10⁹, 104 GB, t = 0.6 ≈ 13 Nov), w10 at t = 0.30 (Quartz); contraction submitted by hand after the check |
| 8 (2026-11-14) | as above | **`c8l4_pp`** finished (3000 iterations): training log −0.48778 (+2.2 % vs Nomura & Imada), ⟨S²⟩ 0.12, but its check fails (+11.9 % vs Hu et al., ⟨S²⟩ 1.85; see the update at the top) → dropped. **`pp_sp`** (spin parity): iteration ≈ 2000 of 3000, E/N −0.49041 (**+1.70 %** vs Nomura & Imada, +1.63 % vs Hu et al.), ⟨S²⟩ 0.15, flat (−0.08 % over the last 1000 iterations); snapshot `c8l4_pp_sp1114` (14 Nov) under an independent long-chain check | W(t) w10 to t = 0.40 (2.1 × 10⁹ strings; shared by all 8×8 J2 = 0.5 states). Contraction of the snapshot (t ≤ 0.30, 24 tasks per channel) after its check |
| 8, J2 = 0.45 | −0.511331 (Nomura & Imada 2021, Table I) | `pp_sp`, warm start from 0.5: iteration 2646, E/N −0.50255 (**+1.72 %**), ⟨S²⟩ ≈ 0.16, no jumps since the sampler fix | w10 propagation done to t = 0.35 (Quartz); contraction (C2) after an accepted state |
| 8, J2 = 0.55 | −0.488820 (Nomura & Imada 2021, Table I) | `pp_sp`: stopped at iteration 1666 (segment 2 crashed at start, Bus error); low level −0.47943 (+1.92 %), but 47 % of the last 500 iterations on the high level (before the sampler fix) | w10 propagation done to t = 0.35 (Quartz) |
| 10 | −0.497629(1) RBM + pair product (Nomura & Imada 2021); −0.497437(7), ⟨S²⟩ 0.038, GCNN (Roth et al. 2023); −0.49718(1) VMC + 1 Lanczos step (Hu et al. 2013) | C4v only (`c8l4`): stopped at iteration 2309, +4.98 %, ⟨S²⟩ 0.98 (failed/cancelled; its contractions failed for want of a finished state). **RBM × pair product** with and without spin parity: Big Red (2026-11-11, 3 × 48 h) | 1e-6 + w6 done; 2e-6 + w8 from the earlier run |
| 12 | — | **dropped (2026-11-11): J2 = 0.5 stops at 10×10.** C4v-only run had stopped at iteration 982, ⟨S²⟩ 0.43 (cancelled) | — |
| ∞ | ≈ −0.4968 (Gong et al. 2014, DMRG); S(k,ω) (Ferrari & Becca 2018) | — | — |

**Old α = 4 square-Heisenberg runs (8–12), analysed 2026-11-08.** These states are not singlets: ⟨S²⟩ grows with L,
and they order in the xy plane (S^zz(π,π) ≈ 2.6 at every L, while S^xx(π,π) grows). Only the rotation average
C_iso = (2C^xx + C^zz)/3 is physical. That average matches Sandvik 1997 to within 0–4 % in S(π,π) and C(L/2,L/2). At
M, the ω ≈ 0.07–0.18 J weight scales as 1/N, i.e. the finite-size tower of states. The figures are in
`PP-Dynamics/NQS-PP-results/analysis_2026-11-08/heisenberg/`.

## Extra: 2D TFIM at g = 3.044 (not one of the five systems)

Kept as is for the benchmark section (user, 2026-11-14): its own analysis (Γ gap, rank 1, t ≤ 0.5), not the five-system
t·J ≤ 1.0 protocol. Figures `tfim30_rerun_{freq_momentum,correlations}.png`, `fig_tfim_compare.png`.

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 8–24 | CNN E, var, S(0), Γ gap (Mendes-Santos, Schmitt & Heyl 2023, Zenodo data) | done: E/N below the CNN at every common L, var/N 6–9× smaller | done: Γ rank 1, t ≤ 0.5 |
| 20, retrained | CNN −3.234049, S(0) 21.80 | done: 1500 iterations, E/N −3.234076, var/N 5.2e-5, S(0) 22.09(18) on the critical scaling | done: w6 (24 × 20k) vs w8 (8 × 20k, same seeds): band shift ≤ 0.1 % for t ≤ 0.5 (+0.0005(3) Γ, +0.006(1) X, +0.009(1) M); Γ pole 0.239(5) vs ⟨ω⟩ = 0.247 |
| 30 | — | α = 4, 2000 iterations: E/N −3.233961, on the 1/L³ trend; **S(0) = 25.1(2), only 78 % of the critical scaling A·L^(1−η) (32.1)**: long-range correlations not converged | done (24 × 20k, w6, t ≤ 0.5): single-mode band, X 6.92(3), (π/2,π/2) 6.54(1), M 9.77(2), v ≈ 3.5. The Γ pole 0.207(6) is not usable: z = 1 predicts about 0.146, and the small S(0) inflates the sum-rule centroid to 0.218. **Rerun:** the energy is flat along a uniform Jastrow (S(0) 26 vs 34 at equal E/N), so the Jastrow is fixed at v = 8e-6 and only the filters train; trained (S(0) 36 → 28–31 during training), **rerun done**: 24 × 20k, w6, t ≤ 0.5, post-processed locally (`PP-NQS-cluster-results/TFIM/PP-NQS-TFIM-rerun__tfim_30x30_g3.044/`): **S(0) = 28.93(32)**, 90 % of the scaling (32.1); **Γ gap 0.183(5)** (jackknife, t ≤ 0.5), 0.176(8) (0.4), 0.179(9) (0.3), stable in rank 1–4, vs ≈ 0.146 from z = 1: an upper bound (long-range correlations still ≈ 10 % short); X 6.91, M 9.74 (unchanged). Figures `tfim30_rerun_{freq_momentum,correlations}.png`; four-method extraction test in progress |

## Dropped: triangular Heisenberg (was system 3 until 2026-11-10)

K is on the k-grid only for L divisible by 3, and M only for even L, so we use L = 6 and 12.

| L | Literature | Our ground state | Our dynamics / bands |
|---|---|---|---|
| 4 | exact −0.5347197 (our Lanczos) | done: C6v-projected complex α = 4: +0.10 %, ⟨S²⟩ 0.004, fidelity 0.998. Plain α = 8 without projection: +3.04 %, fidelity 0.394 | done: within 0.013 J of the exact-state bands at all k; lowest lines 0.92 J (M), 1.04 J (¾K), 2.05 J (½M) |
| 6 (36 sites) | exact −0.5603734 (as quoted in Roth, Szabó & MacDonald 2023, Table III; −0.5604 in Capriotti et al. 1999); GCNN −0.560313(3), ⟨S²⟩ 0.0022 (Roth et al.); exact spectra (Bernu et al. 1994). To verify: same 36-site cluster as our 6×6 | done but **not good enough**: E/N −0.503632, **+10.1 %** vs exact, ⟨S²⟩ 0.31, var/N 0.70. **120° phase prior** (`PRIOR=120`, 2026-11-09; local energy exact to 4 × 10⁻¹⁴ with the prior): local α = 4, 300 iterations: +7.9 % with the prior vs +23.5 % without, but ⟨S²⟩ ≈ 3.9 and a plateau that λ = 8 does not move. Cluster run at α = 8 with the prior (`c8l4_p120`) submitted 2026-11-09 on Big Red 200 | old (untagged) W(t) lost (incident above); fresh propagation in `c8l4_p120` (`REUSE_W=0`, 240 GB), contraction chained to it and to the check `tc_6` |
| 108 sites | GCNN −0.55315(3) (Roth et al.) | — | — |
| 12 (144 sites) | within the QMC sizes behind Capriotti's extrapolation (up to 144 sites) | earlier run stopped (E/N −0.204 at iteration 310, then a noisy-⟨S²⟩ deadlock, fixed). `c8l4_p120` run submitted 2026-11-09 on Big Red 200 (32 CPUs, 4 × 96 h) | 1e-6 + w6 done; 2e-6 + w8 running |
| ∞ | −0.5458(1), m = 0.205(10) (Capriotti, Trumper & Sorella 1999); m = 0.205(15) (White & Chernyshev 2007); roton minima at M (Zheng et al. 2006, series); magnon decay (Chernyshev & Zhitomirsky 2009); S(k,ω) from VMC (Ferrari & Becca 2019) and MPS (Verresen et al. 2019; Drescher et al. 2023) | — | — |

**Why it was dropped.** Every one-layer-RBM variant stalls at +7–8 % on 6×6 against the 36-site exact energy: α = 4
and 8; 3k–12k samples; penalty on, off and delayed (cold, from iteration 450); 120° prior; pair product with d-wave and
s-wave starts (+8.2 %); a long-range Jastrow (+8.1 %, cold and warm); other symmetry sectors. Heavy sampling (128
chains, burn-in 3000) agrees, so the sampler is not the limit (`manuscript/training_knobs.tex`). Coupling paths from the
anisotropic lattice fail on clusters that host the 120° state: on 6×4 the exact ground state crosses a level at
J′ = 0.94–0.96 coming from the square side (overlap 0.23, Marshall weight 0.77 → 0.001) and at J = 0.4–0.6 from the
chain side, and the 6×4 path ends at +5.2 % (on 4×4, which has no crossing, it reaches +0.11 %). Deep equivariant
networks reach the 36-site state (GCNN, Roth et al. 2023). The 4×4 result stays in the paper as the demonstration of a
fully learned sign; the 6×6 failure goes into the limitations. All triangular cluster jobs have ended; nothing is queued.

## Where the direct comparisons are

- **Exact energies:** 6×6 for both J1–J2 points; Shastry–Sutherland at J′ = 0.63 at every size (dimer product); 16-site
  Shastry–Sutherland at all three couplings.
- **Our DMRG:** 6×6 Shastry–Sutherland at 0.72 and 0.80 (bond dimension 1500, calibrated on the square-lattice limit).
- **Exact-state dynamics beyond exact diagonalization:** Shastry–Sutherland 0.63 at 36–100 sites (exact-dimer contraction).
- **Several methods at one size:** 8×8 and 10×10 J1–J2 at J2 = 0.5 (Nomura & Imada, VarBench, GCNN, VMC + Lanczos).
- **Our SSE references:** the bilayer at L = 4, 8, 10, 12 (6 is running).
- **Bands:** the published spectra are infinite-size results (series, QMC + SAC, VMC, MPS) or QMC at their own sizes, so
  we compare the trend with L.

## Open checks

**As of 2026-11-14** (older items below kept for the record):
- Norm sweep over all saved W(t) (`w_norm.jl`); apply the norm rule to every band window.
- 8×8 J2 = 0.5: long-chain checks (`mixtest`) and the snapshot check → contraction of `c8l4_pp_sp1114`.
- 8×8 J2 = 0.45 / 0.55: accepted states (0.55 to resume), then contraction (C2).
- Square 8×8: PP-QMC full run.
- Shastry–Sutherland 8×8: bands with task bootstrap; report multi-line momenta as unresolved under the first-pole protocol
  (at t ≤ 0.4 their lowest line reads 0.1–0.2 J high: 0.63 gives 0.62 J vs the 16-site exact 0.436 J).

Earlier list:

- J1–J2 J2 = 0.5: spin parity, with vs without, at 6–10 (Big Red); decide the recipe for 8×8 / 10×10 dynamics from it.
  Switch the 8×8 check reference from Hu et al. 2013 to Nomura & Imada 2021 (−1.995544 Pauli; VarBench −1.995854)?
- J1–J2 J2 = 0.5: 6×6 pair-product bands (12 Nov) against the Lanczos peaks of Ferrari & Becca, no weight at ω < 0, four
  extraction methods agreeing at M.
- J1–J2 J2 = 0.2: copy the 8×8 extra chunks and redo the X comparison; 10×10 bands after `po_10x10`.
- Bilayer: resubmit the 6×6 dynamics; 10×10 re-propagation to t = 0.35 on Quartz; the 6×6 SSE energy (`E_REF6`).
- Shastry–Sutherland: verify the literature items above; 6×6 0.72 with p4g (Big Red); compare the 0.63 contraction with
  the exact-dimer contraction (sampling error) and two truncations (truncation error).
- Pair product: why a noise-free d-wave f is ill-conditioned on 4×4 (opt-in test cases, `TEST_DWAVE=1`).
- TFIM 30×30: four-method extraction test on the rerun data.
- The journal reference of Zheng, Oitmaa & Hamer 2005 (arXiv cond-mat/0412184).
- Acceptance protocol for every new state, from the 4×4 tests: ΔE, ⟨S²⟩, var/N, robust energies, **and** bands against
  the exact state at t ≤ 0.35. At that window, errors in the state are amplified: C4v α = 4 (+0.28 %) misses M by 0.12 J,
  while the pair-product state (+0.68 %) is within 0.02 J; on Shastry–Sutherland 0.72 (+0.15 %) the t ≤ 0.3 line error
  is 0.08 J.
