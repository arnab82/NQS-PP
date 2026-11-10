# Failed approach: RBM in the vDBF plaquette frame (2026-11-09)

Kept as a record. Not used for any result.

**Idea.** The frustrated J1–J2 Hamiltonian at J2 = 0.5 would be easier for an RBM after the plaquette transformation
of the vDBF paper (Shrikhande, Bachhar, Rodríguez-Jiménez, Valeev & Mayhall, PRX Quantum 7, 043022 (2026), Eq. 23).
That transformation is a layer of disjoint 2×2-plaquette rotations U that takes the Néel state to a product of plaquette
singlets. The RBM is trained on H̃ = U†HU (⟨Ψ|H|Ψ⟩ = ⟨ψ̃|H̃|ψ̃⟩ exactly), so it only learns the correlations on top of
the singlets.

## What was built (all checked)

| file | what |
|---|---|
| `plaquette_frame.jl` | U from the paper's 5 Pauli rotations, made S^z-conserving. Closed-form angles θ = (π/2, −π/2 − atan(1/√5), −atan 2, −π/2, 3π/4) give E_ref = −0.4375 S·S/site at any J2 < 1. H̃ as shared 16×16 (intra) and 256×256 (inter-plaquette) blocks. RBM with 2×2-cell translations plus a learnable per-plaquette term g(c). Fast local energy from e^{±V} tables. Checked against Python U†HU to 5e-9; log-derivatives checked by finite differences. |
| `train_plaquette.jl` | SR trainer: many short chains, `G_REF` / `SIGN_INIT` / `U_FILE` / `SIGN_FILE` / `INIT` options. |
| `dump_plaquette.jl` | exact log ψ̃ for N ≤ 20 (for exact checks after rotating back with U). |
| `plaq_ed.py` | exact 4×4 analysis: frame energy, ground-state compactness and sign structure; writes `u_J2_<J2>.txt`. |
| `sym_frame.py` | a frame covariant under the Néel-preserving group G′ ≅ C4v ({E, C2, md, md′} ∪ {C4, C4³, mx, my} × global spin flip). Built as an intertwiner of the physical and signed representations, polar factor of the group average of the paper's U. Covariance error 5e-15; still maps Néel → singlet. Writes `u_sym.txt`. |
| `train_nk_sym.py` | NetKet test: RBM projected over the 32-element frame group (signed permutations) vs the original frame with the same machinery. The exact 4×4 ground state is invariant under all 32 operations to 6e-15. |

Run from this folder with `julia --project=../../code/env …`; the Python scripts need the NetKet venv of
`benchmarks/netket/`.

## Why it failed (4×4 exact, 64 hidden units ≈ α = 4 unless noted)

| test | original frame | plaquette frame |
|---|---|---|
| exact ground state: largest-configuration weight / participation ratio, J2 = 0.5 | 0.027 / 329 | 0.335 / 8.8 (much more compact) |
| best simple sign rule, J2 = 0.5 (0.2) | Marshall 0.987 (1.000) | per-plaquette rule 0.932 (0.958); symmetric frame 0.949 (0.963) |
| ΔE vs exact, J2 = 0.5, cold start | +4.6 % (no sign rule), +1.42 % (Marshall), C4v-projected +0.28 % | +3.5 % (our code), +3.56 % (NetKet), α = 8: +3.36 % |
| ΔE, J2 = 0.5, warm starts | — | singlet reference +8.0 %, + sign rule +4.6 %, sign rule only +3.0 % |
| ΔE, J2 = 0.2 | +0.15–0.16 % (NetKet) | +5.8 to +13.6 % |
| bands (translation-averaged C(k, t), exact dynamics) | — | **symmetry broken**: ω(π,0) = 0.81 J but ω(0,π) = 1.74 J (exact 1.21 J at both) |

The transformation makes the state compact but scrambles its sign structure. More hidden units do not recover it. The
cell-translation RBM in the frame converges to a direction-dependent state that costs only a few % in energy but gives
wrong bands. The symmetric frame with projection was the remaining test. Its NetKet run (32-term projection) was too
slow: the first job ran 6 h and ended without writing a result. It was dropped once the RBM × pair-product state
reached +0.170 % at 6×6 J2 = 0.5 (`../../manuscript/status.md`).

## Also not adopted: singlet-constrained pair product

`PP_SINGLET=1` (`code/pairproduct.jl`, `code/train_projected.jl`) keeps f(x,y) = f(y,x) through training, so the pair
product is an exact singlet. On 4×4 J2 = 0.5 (α = 4, λ = 4, 400 iterations) it gave +5.2 %, fidelity 0.81 and
⟨S²⟩ 0.15, against +0.68 %, 0.990 and 0.032 unconstrained, with minSR numerical failures (near-singular F). The option
stays in the code, off by default.
