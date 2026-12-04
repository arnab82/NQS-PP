# Bilayer (4π/5,4π/5,π): say that the drawn line carries little weight (1 Dec)

The drawn line stays at the lowest line, 0.88 J (user, 1 Dec). The point is not switched to the dominant pole.

Numbers come from the paper's bilayer pool (`out/poles/bil10iso035_*`, 21 xx / 21 zz tasks, t ≤ 0.35):

| Pole | ω (J) | Weight | Share of S(k) |
|---|---|---|---|
| Lowest line (drawn) | 0.88 | 0.50 | 24 % |
| Second pole | 1.90 | 1.58 | 76 % |

QMC (2×20×20) gives 1.52 J here. No other bilayer momentum on the path has a drawn line below 89 % of S(k).

---

## E1. Results text, L866

**Order:** apply item 7 of `EDITS_bilayer_t035_interim_nov30.md` first. This edit changes one sentence of its REPLACE text.

FIND
```latex
At $(4\pi/5,4\pi/5,\pi)$ two lines share the weight and the window is too short to separate them; the lower line lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```
REPLACE
```latex
At $(4\pi/5,4\pi/5,\pi)$ two lines share the weight and the window is too short to separate them: the lower line, which we show, carries only $24\,\%$ of $S(\mathbf k)$, most of the weight lies in a second pole near $1.9\,J$, and the lower line lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```

## E2 (only if the lowest-pole figure with weight strips replaces Fig. 4). Fig. 4 caption, after the L806 sentence

Add:
```latex
The strips below each panel give the weight of the drawn line (bars) and the total $S(\mathbf k)$ (ticks); at $(4\pi/5,4\pi/5,\pi)$ the drawn line carries $24\,\%$ of $S(\mathbf k)$.
```
