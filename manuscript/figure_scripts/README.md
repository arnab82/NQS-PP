# Paper figure scripts

Copied from `PP-Dynamics/NQS/` (snapshot 2026-11-16) so the scripts behind every figure in `manuscript/figures/` live in this repo.
Code plus the small CSVs the figures read (pooled/bootstrapped PSD-Prony poles, lines, window scans, PP-QMC comparison).
Large operator files, raw signals and training-state binaries are not included.

| file | makes |
|---|---|
| `protocol_bands/paper_style.py` | shared style: white background, white→green heatmaps, violet PP-NQS, green references; `FOLDER` maps figure → `figures/<system>/` |
| `protocol_bands/paper_figures.py` | square 8×8, SS 8×8 + finite size, J1–J2 6×6/8×8, bilayer, TFIM, extraction, PSD vs pencil, window/norm, heatmaps |
| `protocol_bands/paper_figures_extra.py` | training, variance (V-score), time correlations, square finite size |
| `protocol_bands/protocol_bands.py` | band protocol: signals → rank-2 PSD-Prony bootstrap → lowest line (≥ 20 % weight, ω > 0.05 J) |
| `protocol_bands/square/sq10/`, `square/sq8win/` | 10×10 square and 8×8 window scan (t_max 0.25–0.40) |
| `heisenberg_sizes/ppqmc8/` | PP-QMC vs PP-NQS, 8×8 square, same W(t) |
| `bilayer_analysis/` | bilayer 8×8×2 poles |

Run, e.g.: `python3 protocol_bands/paper_figures.py ss j1j2_6` or `python3 -c "import paper_figures_extra as e; e.fig_var_energy()"`
(from `protocol_bands/`). Paths inside the scripts are absolute to the PP-Dynamics checkout (training logs in
`PP-Dynamics/PP-NQS-cluster-results/`); adjust `CR`, `FIGROOT` and the `expanduser(...)` paths to run elsewhere.
