# Manuscript

Every .tex file is a standalone document (own preamble and `\begin{document}`, no `\input`). `./build_parts.sh`
compiles them all and prints pages / errors per PDF.

| File | Content |
| --- | --- |
| `theory_main.tex` | Sec. 2, theory and method, followed by the appendices (merged by Arnab 2026-11-16) |
| `results_discussion.tex` | Secs. 4–5, results and discussion |
| `outline.tex` | the paper outline with status marks |
| `training_knobs.tex` | training settings table |

References from results_discussion to theory_main resolve through `xr-hyper` from the other
files' `.aux`. Figures: `figures/` (copied from `PP-Dynamics/NQS/protocol_bands/`; `REFRESH_FIGS=1 ./build_parts.sh`
re-copies them). Bibliography: `theory_refs.bib`. The macros are repeated in the preamble of each file;
keep them identical. theory_main uses its own bibliography file `theory-appendix.bib` (on Overleaf, not in this folder).

Overleaf: `overleaf_upload/` and `PP-NQS_overleaf_2026-11-16.zip` (same files + `latexmkrc`). Superseded fragments and
drivers: `_superseded_20261116/`.

`status.md`: literature values and our results per system and lattice size; update it as results come in.
