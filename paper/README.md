# Literature for the five PP-NQS systems

One folder per system. Each holds `README.md` (what each paper provides and the reference numbers we compare with),
`references.bib`, and `pdfs/` (arXiv preprints; not committed — run `python3 fetch_pdfs.py` to download them; papers
shared between systems are symlinked). Every number quoted here was checked against the paper's text.

| # | System | Sign | QMC | Folder |
|---|---|---|---|---|
| 1 | Square Heisenberg | Marshall exact | yes | `1_square_heisenberg/` |
| 2 | Square bilayer, J⊥ = 1 | Marshall exact | SSE reference | `2_square_bilayer/` |
| 3 | Triangular Heisenberg | none; learned by the complex RBM | sign problem | `3_triangular_heisenberg/` |
| 4 | J1–J2 square, J2 = 0.2 | Marshall prior + learned corrections | sign problem | `4_j1j2_J2_0.2/` |
| 5 | J1–J2 square, J2 = 0.5 | strongly violated; complex RBM + C4v projection | out of reach | `5_j1j2_J2_0.5/` |

Energies are per site in units of J (S·S); the code uses Pauli units (σ·σ = 4 S·S), so Pauli E/N = 4 × the values here.
