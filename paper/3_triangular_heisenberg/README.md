# 3. Triangular-lattice Heisenberg antiferromagnet

120° order: Bragg peak and Goldstone mode at K, roton-like minima at M. On L×L clusters K needs L divisible by 3
and M needs L even, so our clusters are L = 6, 12.

## Ground state

| quantity | value | source |
|---|---|---|
| E/N, 36 sites, exact | −0.5603734 | Roth, Szabó & MacDonald 2023 (Table III, citing the exact result); −0.5604 in Capriotti 1999 (Table) |
| E/N, 36 sites, GCNN | −0.560313(3), ⟨S²⟩ = 0.0022(5) | Roth, Szabó & MacDonald 2023 |
| E/N, 108 sites, GCNN | −0.55315(3) | Roth, Szabó & MacDonald 2023 |
| E/N (L → ∞) | −0.5458(1) | Capriotti, Trumper & Sorella 1999 (GFMC with SR) |
| ordered moment | M = 0.205(10) (Capriotti 1999); 0.205(15) (White & Chernyshev 2007, DMRG) | |
| exact spectra / tower of states | up to N = 36 | Bernu, Lecheminant, Lhuillier & Pierre 1994 |

For our 6×6 run: E_REF6 = 4 × (−0.5603734) = −2.2414936 (Pauli), provided their 36-site cluster is our 6×6 rhombus
(the standard C6v-symmetric 36-site cluster; check the cluster vectors in Bernu 1994 before quoting ΔE).

## Excitations (the comparison for our bands)

| result | source |
|---|---|
| series expansion: roton-like minima at the midpoints of the zone edges (M), strong downward renormalization | Zheng et al. 2006 |
| spin waves with magnon decay, spectrum renormalization, singularities | Chernyshev & Zhitomirsky 2009 |
| strong interactions avoid decay (DMRG dynamics) | Verresen, Pollmann & Moessner 2019 |
| VMC dynamical structure factor: magnons, spinons, gauge fields (J1–J2) | Ferrari & Becca 2019 |
| Schwinger bosons beyond mean field, S(q, ω) | Ghioldi et al. 2018 |
| MPS dynamics: symmetry-broken vs liquid phases | Drescher et al. 2023 |

## Our status

4×4 (no K point): C6v-projected complex α = 4, λ = 4, cold start, no sign prior: +0.10 % vs exact, fidelity 0.9984,
⟨S²⟩ 0.004; bands within 0.013 J of the exact-state bands at every k. 6×6 and 12×12: Quartz runs.
