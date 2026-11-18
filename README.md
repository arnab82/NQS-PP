# NQS-PP: Pauli propagation contracted with neural quantum states

**Private, unpublished work.** This is the `study` branch: the paper and the research runs. The software lives on
branch `main` of the same repository as the Julia package **PauliNQS.jl** (library in `src/`, drivers in `scripts/`,
tests and CI). Check both out side by side:

```bash
git clone git@github.com:arnab82/NQS-PP.git NQS-PP            # branch main: PauliNQS.jl
git -C NQS-PP worktree add ../NQS-PP-study study               # this branch
julia --project=NQS-PP-study/env -e 'using Pkg; Pkg.instantiate()'   # env/ uses PauliNQS from ../NQS-PP
```

Study scripts run with `julia --project=<NQS-PP-study>/env` (or the package root) and load the code with
`using PauliNQS`; drivers are called from `NQS-PP/scripts/`.

Dynamical spin correlations $C_j(t) = \langle\psi|\sigma^a_c(t)\,\sigma^a_j|\psi\rangle$ of 2D quantum magnets: the
operator $\sigma^a_c(t)$ is evolved by Pauli propagation (Heisenberg picture, coefficient + weight truncation), the ground state
$|\psi\rangle$ is a point-group-projected restricted Boltzmann machine trained with a spin penalty, and the contraction is a Monte
Carlo average over $|\psi|^2$. Magnon bands $S(\mathbf k, \omega)$ follow from PSD-Prony fits of $C(\mathbf k, t)$.

For the sign-free models (square, bilayer) the same saved $W(t)$ is also contracted with a **valence-bond projector QMC**
ground state (**PP-QMC**, `src/vb_pp_qmc.jl` in PauliNQS): loop-update sampling (Sandvik & Evertz 2010) and a closed-form estimator per
Pauli string and configuration,

$$
\langle P\,\sigma^z_j\rangle = (-1)^{|x\wedge A|}\, i^{|x\wedge z|}\, (-1)^{z\cdot s_x}\, (-1)^{s_x[j]}
$$

when x is even on every loop
and z is odd on exactly the loop of j (else 0), which costs O(Pauli weight) bit operations; the x channel is the z kernel
after the relabelling X→Z→Y→X (exact for singlets). Frustrated models (Shastry–Sutherland, J1–J2) have a sign problem in
QMC and use the NQS.

## The five systems

| # | System | Ground state | Status (2026-11-11) |
|---|---|---|---|
| 1 | Square Heisenberg | NQS; sign-free → also PP-QMC | 6×6 and 8×8 bands done (1e-6 + w8; 8×8 X dip ratio 0.934, series 0.914); 10×10 / 12×12 with the old α = 4 states; C4v-projected 10–16 training |
| 2 | Square bilayer, J⊥ = J | NQS; sign-free → also PP-QMC; our SSE for energies | 6×6×2 bands done, vs the QMC of Lohöfer et al. 2015 (gap at (π,π,0) 2.43 vs 2.34 J; (0,0,π) 2.42 vs 2.31 J; S(k) close); 8, 10 running; **stops at 10×10**. PP-QMC on the saved 6×6 W(t): probe on Big Red |
| 3 | Shastry–Sutherland, J′ = 0.63 / 0.72 / 0.80 (replaced triangular, 2026-11-10) | NQS (p4g-projected); exact dimer product at 0.63 | 16 sites: bands vs exact dynamics. 6–10: single-line momenta reliable at t ≤ 0.4; multi-line momenta read high (0.63: 0.62 J vs the 16-site exact 0.436 J) → long runs to t = 2 (exact-dimer contraction) |
| 4 | J1–J2 square, J2 = 0.2 | NQS (C4v-projected, complex α = 8) | 6, 8, 10 bands done; (π/2,π/2) 2.20 J between the VMC values at J2 = 0 and 0.3 (2.39 / 1.93 J, Ferrari & Becca 2018); intensity profile as VMC / spin waves |
| 5 | J1–J2 square, J2 = 0.5 | NQS × pair product (C4v) | 6×6 +0.17 % vs exact, bands pending; 8, 10 training; **stops at 10×10** |

Literature with reference numbers for each system: `paper/`. Current status per system and lattice size, next to the
literature values: `manuscript/status.md` (updated as results come in).

## Layout

| folder | contents |
|---|---|
| `theory/` | tutorial and step-by-step derivations of the method, tied to the code |
| `env/` | study environment: PauliNQS (from the `main` checkout at `../NQS-PP`) and the packages study scripts load directly |
| `cluster-submission/` | the self-contained bundle that is rsynced to Quartz / Big Red 200: submission scripts for every campaign (see its README, §9–11 for the current projected runs and the staged dynamics). It still carries its own copy of the library files (from before the package split) because jobs submitted from it are running; new deployments should copy `NQS-PP/src` + `NQS-PP/scripts` instead |
| `manuscript/figure_scripts/` | the scripts and small CSVs behind every paper figure (band protocol, heatmaps, full-BZ maps, TFIM, Shastry–Sutherland exact-dimer bands), copied from the analysis folders in PP-Dynamics |
| `manuscript/` | paper outline |
| `paper/` | literature for the five systems: notes with reference numbers, BibTeX, PDFs (`fetch_pdfs.py`, not committed); `*/digitized/` reference data read off published figures (Lohöfer et al. 2015 Fig. 3, Ferrari & Becca 2018 Fig. 3) |
| `local_4x4_checks/` | 4×4 checks of every system against exact results: `data/`, `figures/` |
| `example/` | end-to-end 4×4 triangular example (train → check → exact dynamics → bands) |
| `benchmarks/` | NetKet vs our code, same ansatz (`benchmarks/netket/`) |
| `failed_approaches/` | approaches that did not work, kept with their evidence (e.g. the RBM in the vDBF plaquette frame) |

## Quick start

```bash
julia --project=env -e 'using Pkg; Pkg.instantiate()'   # PauliNQS from ../NQS-PP (branch main), PauliOperators pinned
bash ../NQS-PP/test/run_tests.sh                        # the package test suite (≈ 8 min); CI runs it on branch main
example/run_example_4x4.sh                              # 5–10 minutes
```

Cluster: `rsync -avP cluster-submission/ <user>@<cluster>:~/file-transfer-NQS/`, then follow
`cluster-submission/README.md` (training: `submit_*_projected_large.sh`; dynamics: `STAGE=prop` then
`STAGE=contract ./submit_*_projected_dynamics.sh`).
PP-QMC on a saved W(t): `PROBE=1 ./submit_pp_qmc.sh` (one task, 500 samples, t ≤ 0.3: timing), then
`./submit_pp_qmc.sh` (default bilayer 6×6×2; `LATENV`, `RUNDIR`, `TAG` for other runs).

## Cost (8×8 square Heisenberg)

Time to solution = ground state + the slowest parallel task (tasks split the samples; every task propagates W(t) itself).

| | CAMPS-PP (Kemper et al., arXiv:2607.24924) | PP-NQS |
|---|---|---|
| ground state | ≈ 40 h (DMRG, D = 2000, then truncated to D = 800) | ≈ 0.5 h (RBM α = 4, minSR, 32 threads; estimated from 10×10, 34 min) |
| propagation + contraction | ≈ 20 h; W(t) clipped at 10⁻³ before the MPO | 1.0 h per task (8 tasks × 20k samples, 32 threads); all 1.3 × 10⁷ strings of the 10⁻⁶ + w6 run |
| total | ≈ 60 h | ≈ 1.5 h |

Same pipeline at 10×10: 0.6 h + 1.75 h; 12×12: 1.3 h + 2.5 h (48 threads). PP-QMC contraction: ≈ 10 ns per string and
configuration (4×4, 8 threads), independent of the bond structure.

## Conventions

The code uses Pauli operators: $H = \sum_b J_b (XX + YY + ZZ) = 4 \sum_b J_b\, \mathbf S\cdot\mathbf S$, so code energies are 4 × the S·S energies
quoted in the literature, and bands are reported in $J$ ($\omega_{\rm Pauli}/4$).
