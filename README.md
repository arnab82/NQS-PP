# NQS-PP: Pauli propagation contracted with neural quantum states

**Private, unpublished work.** Dynamical spin correlations C_j(t) = ⟨ψ|σ^a_c(t) σ^a_j|ψ⟩ of 2D quantum magnets: the
operator σ^a_c(t) is evolved by Pauli propagation (Heisenberg picture, coefficient + weight truncation), the ground state
|ψ⟩ is a point-group-projected restricted Boltzmann machine trained with a spin penalty, and the contraction is a Monte
Carlo average over |ψ|². Magnon bands S(k, ω) follow from PSD-Prony fits of C(k, t).

## The five systems

| # | System | Sign | QMC | Status |
|---|---|---|---|---|
| 1 | Square Heisenberg | Marshall exact | yes | 6×6 bands done (w8); 8×8 singlet campaign on the cluster |
| 2 | Square bilayer, J⊥ = 1 | Marshall exact | our SSE | 4×4 projected state at the SSE energy, ⟨S²⟩ ≈ 0; 6×6–12×12 running |
| 3 | Triangular Heisenberg | learned by the complex RBM | sign problem | 4×4: +0.10 %, bands within 0.013 J of exact; 6×6, 12×12 (K and M on the grid) on Quartz |
| 4 | J1–J2 square, J2 = 0.2 | Marshall prior + learned corrections | sign problem | 6×6–12×12 running |
| 5 | J1–J2 square, J2 = 0.5 | strongly violated; complex RBM + C4v projection | out of reach | 4×4: +0.28 %, bands within 0.01 J; 6×6–12×12 running |

Literature with reference numbers for each system: `paper/`. Current status per system and lattice size, next to the
literature values: `manuscript/status.md` (updated as results come in).

## Layout

| folder | contents |
|---|---|
| `theory/` | tutorial and step-by-step derivations of the method, tied to the code |
| `code/` | the Julia library (canonical source): RBM / projected RBM, training, checks, Pauli propagation, contraction, bands, PSD-Prony, SSE QMC for the bilayer, pinned environment `code/env` |
| `cluster-submission/` | the self-contained package that is rsynced to Quartz / Big Red 200: submission scripts for every campaign (see its README, §9–11 for the current projected runs and the staged dynamics). Library files are copied from `code/` by `code/sync_to_cluster_package.sh` |
| `manuscript/` | paper outline |
| `paper/` | literature for the five systems: notes with reference numbers, BibTeX, PDFs (`fetch_pdfs.py`, not committed) |
| `local_4x4_checks/` | 4×4 checks of every system against exact results: `data/`, `figures/` |
| `example/` | end-to-end 4×4 triangular example (train → check → exact dynamics → bands) |
| `test/` | validation suite: fast kernels, SR = minSR, propagate-once = live, fast = generic contraction, pair-product kernels and contraction (`test_pp_contraction_4x4.jl`), package sync |
| `benchmarks/` | NetKet vs our code, same ansatz (`benchmarks/netket/`) |
| `failed_approaches/` | approaches that did not work, kept with their evidence (e.g. the RBM in the vDBF plaquette frame) |

## Quick start

```bash
(cd code/env && ./setup_env.sh)          # Julia 1.11; pins nmayhall/PauliOperators.jl@df3430bd
test/run_tests.sh                        # a few minutes
example/run_example_4x4.sh               # 5–10 minutes
```

Cluster: `rsync -avP cluster-submission/ <user>@<cluster>:~/file-transfer-NQS/`, then follow
`cluster-submission/README.md` (training: `submit_*_projected_large.sh`; dynamics: `STAGE=prop` then
`STAGE=contract ./submit_*_projected_dynamics.sh`).

## Conventions

The code uses Pauli operators: H = Σ_b J_b (XX + YY + ZZ) = 4 Σ_b J_b S·S, so code energies are 4 × the S·S energies
quoted in the literature, and bands are reported in J (ω_Pauli / 4).
