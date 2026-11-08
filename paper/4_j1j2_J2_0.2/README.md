# 4. J1–J2 square lattice, J2/J1 = 0.2 (Néel phase, frustrated)

| quantity | value | source |
|---|---|---|
| E/N, 4×4 (16 sites), exact | −0.619874 | Schulz, Ziman & Poilblanc 1996 (Table; = our Lanczos −2.479496 Pauli) |
| E/N, 6×6 (36 sites, A1), exact | −0.599046 → Pauli −2.396184 | Schulz, Ziman & Poilblanc 1996; same value in Choo, Neupert & Carleo 2019 |
| 6×6 CNN | −0.59895(1) | Choo, Neupert & Carleo 2019 |
| 40-site exact diagonalization | energies and order parameters across J2 | Richter & Schulenburg 2010 |
| series expansions: phases and transitions | Néel order at J2 = 0.2 | Sushkov, Oitmaa & Zheng 2001 |
| GCNN / large clusters | method benchmark | Roth, Szabó & MacDonald 2023 |
| **dynamical structure factor across J2** (magnons in the Néel phase, continuum toward the paramagnet) | | Ferrari & Becca 2018 |

## Our status

4×4: plain α = 8, λ = 4 → +0.72 %; projected states on the cluster (6×6–12×12, J2 = 0.2 and 0.5). Reference for
6×6 training: E_REF = −2.396184 (Pauli) — not yet passed by the cluster scripts (they use J2 = 0.5 references only).
