# Literature check: S(k,ω) of the square-lattice J1–J2 model on 8×8 at J2/J1 = 0.45–0.55 (2026-11-15)

Question: has anyone published the dynamical structure factor on an 8×8 cluster in the intermediate regime
(J2/J1 ≈ 0.45–0.55)? Method: seven web searches (ED, DMRG / tensor networks, NQS, VMC / mVMC, CPT) plus reading the
abstract / full text of the closest hits. Not a full arXiv listing scan — re-check before submission.

## Found (closest work)

| Work | Method | Sizes | J2/J1 | Relevance |
|---|---|---|---|---|
| Ferrari & Becca, PRB 98, 100405(R) (2018), arXiv:1805.09287 | VMC (Gutzwiller-projected, dynamical) | 22×22 (VMC); 6×6 exact Lanczos | 0, 0.3, 0.45, 0.55 (VMC); 0.5 (Lanczos) | our references; no 8×8 |
| Zhang, "Neural Polaron", arXiv:2606.22644 (June 2026) | neural many-body operators on an NQS ground state | 4×4 (vs ED), 8×8 (J2 = 0 vs QMC) | 0 < J2 < 0.4 only | **only 8×8 S(k,ω) found**; overlaps our 8×8 J2 = 0.2, not 0.45–0.55 |
| Yu et al., arXiv:1805.07915 (2018) | cluster perturbation theory (+ VMC) | infinite-lattice CPT from small clusters | Néel ≲ 0.4, intermediate, stripe ≳ 0.6 | spectra across the phase diagram, not a finite 8×8 cluster |
| Mendes-Santos, Schmitt & Heyl, arXiv:2303.08184 (2023) | NQS real-time evolution | up to 24×24 | — (2D TFIM) | method precedent, other model |
| "Kibble–Zurek dynamics …", arXiv:2609.05556 (2026) | neural subspace method | up to 16×16 | quench across 0.49 | real-time quench, not S(k,ω) |
| Richter & Schulenburg, EPJB 73, 117 (2010) | ED, N = 40 | 40 sites | full range | statics (energies, correlations), not S(k,ω) |
| Nomura & Imada, PRX 11, 031034 (2021) | RBM × pair product | 8×8 … 18×18 | 0.45, 0.5, 0.55 … | ground-state energies (our 8×8 references) |

## Not found
No S(k,ω) on 8×8 (or 10×10, 12×12) at J2/J1 = 0.45, 0.5, 0.55 by ED, DMRG/TN, NQS or VMC.

## Suggested wording (after a final arXiv scan)
"To our knowledge, the dynamical structure factor of the J1–J2 model on 8×8 clusters in the intermediate regime
(0.45 ≤ J2/J1 ≤ 0.55) has not been reported; the closest results are VMC on 22×22 [Ferrari & Becca 2018], exact Lanczos
on 6×6 [same], and neural-operator spectra on 8×8 for J2/J1 < 0.4 [Zhang 2026]."
