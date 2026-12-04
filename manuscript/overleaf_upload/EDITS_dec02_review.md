# Review of dec02_overleaf.tex — placement, numbers (A), decisions (B), stale text (C), figures (D)

Line numbers refer to `manuscript/dec02_overleaf.tex` (3334 lines). Nothing in dec02 was edited.
Data: 6×6 J₂ = 0.5 new pool = 58 xx / 58 zz tasks (`j1j2_05_6_dec02_x58z58_*`), t ≤ 0.35 unless stated.

---------------------------------------------------------------------------------------------------
## 0. Apply first

* **Spin parity is still in dec02** (e.g. L1216 "with spin-parity projection it is 1.45 %…", the
  "Spin-parity projection" subsection, the costs and ansatz table rows). Apply `EDITS_remove_spin_parity.md` (7 items)
  and upload `upload_figures_new/appendix/fig_marshall_v2.pdf`.

---------------------------------------------------------------------------------------------------
## 1. Section placement — what sits in the wrong place

| # | Where | Problem | Move to |
|---|-------|---------|---------|
| P1 | L337–342, L383–385 (MPS paragraphs inside "Neural-network ground states") | about MPS contraction, not the NQS | "Neural-network vs alternative contractions" (L546) |
| P2 | L1928–1961 "Protocol and its tests" (end of the Spectral-extraction appendix) and the test numbers in L1829–1838 | duplicates "Extraction diagnostics" (L2326) | merge both into "Extraction diagnostics"; leave only the definitions in "Spectral extraction" |
| P3 | L809–817 (6×6 exact-signal comparison inside "Real-time correlators") | a validation result, not about the panels | "Validation and accuracy" (L712), or the J₂ = 0.5 appendix (L2970) |
| P4 | L1963 "Comparison with TDVP-NQS and MPS", L3177 "Large-lattice comparison with TDVP-NQS", L3247 "PP-NQS vs DMRG/PP-MPS" | three appendices on the same comparison | one appendix: (a) TDVP on 4×4, (b) TDVP on large lattices, (c) MPS ground states / PP-MPS |
| P5 | L2431 "Validation on 16 sites" | its own appendix, but it is the error budget's data | subsection of "Error budget and validation" (L2197) |
| P6 | L2555 "AFM Heisenberg results" | also contains the J₁–J₂ subsections and the fullbz figure (with TFIM) | rename to "Model-by-model results"; put `fig:fullbz-all` before the TFIM appendix or at the head of this one |
| P7 | L3011 "NQS ground states: training and convergence" | far from the VMC appendix | right after "Variational Monte Carlo: training and acceptance" (L1238) |
| P8 | Marshall analysis (inside "Learned signs…", L2257) | sign structure belongs with the ansatz | after "RBM × pair product" (L1166) |
| P9 | L2238 "Exact lattice symmetry", L2257 "Learned signs at small constant cost" (in "Cost analysis") | repeat L329/L345 and L1104/L1124 | keep only the cost numbers in "Cost analysis"; delete the repeated description |
| P10 | `fig:fullbz-all` panel letters (caption L2575: a TFIM, b square, c/d bilayer, e J₁J₂ 0.2, f J₁J₂ 0.5) | text uses the old letters | see C5 below |

---------------------------------------------------------------------------------------------------
## A. Numbers

### A1 — 6×6 claims that can't be checked against the table
The old "7 of 9, 0.10 vs 0.16 J" sentence is gone from dec02. The remaining sentence (L815) is fixed in C1.
Two notes for the table (`tab:compare`, L745–747):
* The Lanczos values 0.50 / 1.45 / 0.78 are from the status notes (read by eye). A digitization of the vector lines of
  F&B 2018 Suppl. Fig. 5 (`paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv`) gives 0.466 / 1.426 / 0.738.
  Pick one source and state it. The eye-read values are fine if footnoted "read off Suppl. Fig. 5, ±0.03 J".
* The fair same-lattice comparison is the **exact spectrum fitted the same way** (t ≤ 0.35, rank 2): M 0.52, (2π/3,π/3) 1.50, X 0.93.

### A2 — 6×6 X value: 0.89(8) is the old pool
Current values: **X = 0.93(3) J** (t ≤ 0.35), 0.94(4) (t ≤ 0.30); the exact same fit gives **0.93(4)**. 0.89(1) is (π,2π/3).

**L941** FIND:
`At $X$, two exact eigenstates lie closer than the frequency resolution of the time window, and the extracted line, $0.89(8)\,J$, lies close to the lower of them ($0.78\,J$), within $1.4$ standard errors.`
REPLACE:
`At $X$, two exact levels, $0.78$ and $1.33\,J$, lie closer than the frequency resolution of the time window; the extracted line, $0.93(3)\,J$, lies between them and coincides with the exact spectrum fitted over the same window, $0.93(4)\,J$.`

**L3002–3006** ("What is resolved", J₂ = 0.5) FIND:
`the windows agree
within 0.08\,$J$ and the pencil within 0.03\,$J$.
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within error, and X, 0.89(8)\,$J$, lies 0.11\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), within 1.4 standard deviations. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.2--0.3\,$J$, as expected from their weight, and are shown with these errors.`
REPLACE:
`the windows $t\le0.30$ and 0.35 agree
within 0.03\,$J$.
Against the exact spectrum fitted over the same window, M, X and $(2\pi/3,\pi/3)$ agree within 0.04\,$J$; X, 0.93(3)\,$J$, lies between the two
exact levels at X (0.78 and 1.33\,$J$), which the window cannot separate. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.09--0.14\,$J$, as expected from their weight, and are shown with these errors.`

Check before pasting: the window agreement (0.03 J) and the pencil number should be read from `tab:app-j1j2-05` once it holds
the new pool. Window shifts 0.30 → 0.35 on the six strong momenta: X 0.01, (π,π/3) ≤ 0.03, M 0.01.
Errors near Γ at t ≤ 0.35: (π/3,π/3) 0.14, (0,π/3) 0.09, (0,2π/3) 0.10 J.

### A3 — 10×10 square
* `tab:compare` 10×10 X: **2.43(5) → 2.42(5)** (`square_sizes_dip.csv`: 2.42482 ± 0.0532; L1939 already says 2.42(5)).
* Dip at 10×10: **0.13(5) → 0.13(6)** at L866 and L2621 (sdip 0.0556).
* Optional: L865 8×8 dip 0.17(1) is the t ≤ 0.35 value (sdip 0.0117), so add "($t\le0.35$)" or quote the production window.

### A4 — 6×6 retained norm at t = 0.35
The local norm file stops at t = 0.30 (0.9959). The t = 0.35 value is only on Quartz. Run there:
```
cd /N/slate/$USER/PP-NQS/j1j2-projected/6x6_J20.5/c8l4_pp/dyn_cut1e-6_w10/
grep -h -E "t ?= ?0\.35.*norm|norm.*t ?= ?0\.35" *.log *.out *.csv 2>/dev/null | head
```
(Don't grep the W binaries.) Expected ≈ 0.987–0.989, which would be inside the 98 % rule. The number goes into C4.

### A5 — methods table 6×6 row (`tab:app-methods`, L2366) was the old run. New pool, same protocol (t ≤ 0.30, η = 0):
FIND:  `$J_1$--$J_2$ 0.5, 6$\times$6 & 10 & 0.008 & 0.015 & $+0.27$ & 0.90 \\`
REPLACE: `$J_1$--$J_2$ 0.5, 6$\times$6 & 10 & 0.012 & 0.024 & $+0.27$ & 0.80 \\`
Knock-on edits:
* **L2344** "a median of 0.001--0.015\,$J$" → "0.001--0.024\,$J$".
* L2337 rank-1 range 0.12–0.27 J is unchanged (new value +0.270).
* L2339 (rank 1 at X 1.21 J, rank 2 0.93) already matches the new pool (`x58z58_rank1_T0.35.csv`).
* `fig_psd_vs_pencil_v2` (L2351) still plots the old 6×6 points. Regenerate it as `fig_psd_vs_pencil_v3` (offered).

### A6 — F&B 2020 10×10 gap 0.216(3) J
Verified: Fig. 4 upper panel, L = 10, J₂ = 0.50: 0.2161 ± 0.0033 (vector-path extraction,
`paper/5_j1j2_J2_0.5/literature/ferrari_becca_2020_triplet_gap_M.csv`). It agrees with Chen–Heyl 0.2209(14).
dec02 dropped it from the text and table, but `fig_j1j2_sizes_all` (i) still draws it (square symbol) and the caption (L2993)
still cites \cite{FerrariBecca2020}. Either way is fine; choose one:
* (a) keep the figure and restore a short footnote $f$: "VMC: $0.216(3)\,J$ \cite{FerrariBecca2020}, Fig. 4"; or
* (b) remove the square from (i) and "and VMC \cite{FerrariBecca2020}" from the caption (redraw needed).
Recommendation: (a). Two independent same-lattice values make the comparison stronger.

---------------------------------------------------------------------------------------------------
## B. Decisions — recommendations

* **B1 headings (items 37, 38, 40–43, 45, 47, 48).** Remove them.
  - "Protocol and its tests" is absorbed by P2.
  - In "What limits the method" (L2302–2318), turn the three `\subsubsection`s into bold run-in `\paragraph`s,
    matching the model appendices.
* **B2 16-site bilayer table (L2707–2721).** Cut the table and keep one sentence: L771 cites the 0.08 J truncation share at
  (π,π,π) from this test, so that number must stay in the text.
* **B3 state-quality table (`tab:app-conv`).** Keep the 4×4 rows. They are the only rows with an exact reference, and the
  conclusions "α = 2 fails, α ≥ 4 agrees" and "M within 0.01–0.03 J" rest on them.
  To shorten, cut the 6×6 rows instead, or shorten the paragraph (L3078–3093) to:
  "On 4×4, every state with α ≥ 4 reproduces the exact C(r,t) within the statistical error (median |ΔC|/σ = 1.0 and 0.65), and only
  the α = 2 state (+2.6 %) fails. On 6×6, the M line moves from 0.327(3) to 0.284(2) J between α = 2 and 16, while the energy changes
  by 0.07 %; the variance tracks this better than the energy."
* **B4 footnote d (L762).** REPLACE the footnote text with:
  `$^{d}$No large-lattice spectrum has been published at $J_2/J_1=0.5$. The values in parentheses are $22\times22$ VMC at $J_2/J_1=0.45$ (N\'eel) and $0.55$ (gapless spin liquid), which straddle the transition near $0.48$ \cite{FerrariBecca2018}, and are given for context only.`
* **B5 L893 (first occurrence; L2700 has the same opening).** FIND `All momenta but two lie within $0.24\,J$ of the larger-lattice QMC line.`
  REPLACE `Except at two momenta, the lines lie within $0.24\,J$ of QMC on the larger lattice.`
* **B5 L936.** FIND `Between $\Gamma$ and $X'$, $(0,\pi/2)$ is window-limited and $(0,\pi/4)$ is not resolved; at $M$ the weight lies in a near-zero pole.`
  REPLACE `Three momenta are not fitted as lines: $(0,\pi/2)$ is window-limited, $(0,\pi/4)$ is not resolved, and at $M$ the weight lies in a pole near zero frequency.`

---------------------------------------------------------------------------------------------------
## C. Out-of-date text

### C1 — Real-time correlators, 6×6 paragraphs (L809–817) → new pool, t ≤ 0.35
Recomputed by comparing the PP-NQS C(k,t)/C(k,0) with the exact C(k,t) rebuilt from the Lanczos spectrum (`synfull58`, noise-free):
* max |ΔC| over the window: 0.013–0.055 at all nine momenta.
* first moment (initial slope of Im C): within 0.05 J₁ at the six strong momenta; 0.10 J₁ at (π/3,π/3).
* rank-2 vs the exact same fit: within 1.3σ at 8 of 9 momenta; M −0.04 J₁ (2.6σ).
* exact same fit − exact lowest level: X 0.19, (π,π/3) 0.10, (0,π/3) 0.31, (0,2π/3) 0.30 J₁.

FIND:
`We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.30$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.05\,C(\mathbf k,0)$ at the seven momenta with $S(\mathbf k)>0.35$, and by $0.09$ and $0.14\,C(\mathbf k,0)$ at the two weakest momenta, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.06\,J_1$ at the strong momenta.`
REPLACE:
`We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.35$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.055\,C(\mathbf k,0)$ at all nine momenta, including the two weakest, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.05\,J_1$ at the strong momenta.`

FIND:
`and the PP-NQS lines agree with them within about one standard error at every momentum.
The remaining differences from the exact lowest lines, $0.1$--$0.5\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.30$ to separate them.`
REPLACE:
`and the PP-NQS lines agree with them within $1.3$ standard errors at eight of the nine momenta; at M the difference is $0.04\,J_1$.
The remaining differences from the exact lowest lines, $0.1$--$0.3\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.35$ to separate them.`

* Fig. 3 caption L801: "(g,\,h)~… on $6\times6$ ($t\le0.30$)" → "($t\le0.35$)". **Panel (g) must be redrawn**:
  `fig_correlations_main.py` L72–73 still reads `j1j2_05_6_signals.csv` / `j1j2_05_6_tJ1.2_boot_r2.csv` (old pool, 0.30).
  Switch it to `j1j2_05_6_dec02_x58z58_signals.csv` + `poles/j1j2_05_6_dec02_x58z58_t0.35_boot_r2.csv`, window 0.35,
  and save as a new file name (see D).
* The "window scan … t ≈ 1–1.5, rank 4–5" sentence is about the exact signal only, so it stays.

### C2 — "largest deviation 0.15(28) J" (L775) vs 0.46 J in `fig_j1j2_sizes_all` (g)
Both numbers are correct, but each uses a different reference:
* `fig:accuracy` / L775: reference = **exact signal fitted the same way** (rank 2, t ≤ 0.30) = 1.893 J. PP-NQS 2.043 → +0.15(28).
* panel (g): open diamond = **exact lowest level with ≥ 20 % weight** = 1.580 J (weight 31 %). The same PP-NQS 2.04 → +0.46.
Fix in the text (no number changes). L775 FIND `The largest deviation is $0.15(28)\,J$,`
REPLACE `The largest deviation from the exact signal fitted the same way is $0.15(28)\,J$,`.
Also add one clause to the `fig:j1j2` caption after "Open diamonds: exact Lanczos lines of the same lattice":
"(lowest level with ≥ 20 % weight; at weak momenta the window cannot separate it from the next level, see \cref{fig:accuracy})".

(Checked 2 Dec: `fig_accuracy_row` does **not** plot the 6×6 J₂ = 0.5 points — they were dropped on 23 Nov — so that figure and the
L770 claim are unaffected by the new pool. No regeneration needed.)

### C3 — truncation test "w=8 → 0.28 J, w=10 → 0.50 J" (L950, L2312)
0.28 J is not in any current output. The w = 8 run on disk (`j1j2_05_6_w8_t035_lines.csv`) gives M = 0.46(4) at t ≤ 0.30 and
**0.37(5) at t ≤ 0.35**; the production w = 10 value is **0.48(1)**.
L2312 FIND `$w=8$ shifts the line at $(\pi,\pi)$ to 0.28\,$J$, whereas $w=10$ gives 0.50\,$J$, in agreement with the exact value of 0.50\,$J$.`
REPLACE `at $t\le0.35$, $w=8$ lowers the line at $(\pi,\pi)$ to 0.37(5)\,$J$, whereas $w=10$ gives 0.48(1)\,$J$, in agreement with the exact value.`
L950 FIND `shifts the \(M\)-point line from \(0.50\,J\) with \(w=10\), in agreement with the exact value, to \(0.28\,J\) with \(w=8\);`
REPLACE `shifts the \(M\)-point line from \(0.48(1)\,J\) with \(w=10\), in agreement with the exact value, to \(0.37(5)\,J\) with \(w=8\) (\(t\le0.35\));`
(If you remember a w8 run that gave 0.28, tell me which one. Memory has only "w8 biases (π,π)".)

### C4 — window-exception lists miss the 6×6 (L687, L1903, L1935, L2404, also the `tab:compare` caption L755 which already has it)
Add to each list: "and $t\le0.35$ for the $6\times6$ lattice at $J_2/J_1=0.5$ (retained norm [A4] %)".
* If A4 ≥ 98 %, list it with the 10×10 square ("within the rule").
* If A4 < 98 %, list it with the below-threshold exceptions, and say "three" instead of "two" at L1903.
* L1940 "For the other 10$\times$10 operators …" can take "and 0.9959 at $t=0.30$ (6$\times$6, $J_2/J_1=0.5$)".

### C5 — `fig:fullbz-all` panel letters
* L2502 `\cref{fig:fullbz-all}h` → `a`.
* L2643 `\cref{fig:fullbz-all}a` → `b`.
* L2749 `\cref{fig:fullbz-all}b, c` → `c, d`.
* Also check "9.8 J at M" (L2502) against panel (a). I have not re-read the plotted value.

---------------------------------------------------------------------------------------------------
## D. Figures (new file names, nothing overwritten)

Built 2 Dec, in `upload_figures_new/`:
* `main/fig_correlations_main_v2.pdf` — panel (g) = new 6×6 pool, t ≤ 0.35; other panels unchanged.
  L794: `main/fig_correlations_main.pdf` → `main/fig_correlations_main_v2.pdf`; caption L801 `$6\times6$ ($t\le0.30$)` → `$6\times6$ ($t\le0.35$)`.
* `appendix/fig_psd_vs_pencil_v3.pdf` — 6×6 J₂ = 0.5 points from the new pool (matches the A5 table row).
  L2351: `appendix/fig_psd_vs_pencil_v2.pdf` → `appendix/fig_psd_vs_pencil_v3.pdf`.

Not needed: `fig_accuracy_row` (no 6×6 J₂ = 0.5 points), `fig_window_norm_v2` (kept as is).
Still open (reviewer list D): outliers in Fig. 3(c, d), var_energy (b) legend, training-plot axis, cost_8x8 labels, fss_noss title.
