# 16-site bilayer, PP-NQS with 1e-6 + w10 -- FINAL, all 4 xx + 4 zz tasks (8 000 samples per time step and channel), 25 Nov 02:20
Source: benchmarks/mps_pp/acc_tbilayer16_w10_nqs/acc_summary.txt. Line deviations from exact (J): 0.029, 0.016, 0.027, 0.025, 0.101, 0.007, 0.010
-> median 0.024 J, largest 0.10 J at M, k_z=pi (= (pi,pi,pi), S = 6.18); truncation alone (PP x exact) gives 0.082 there.
fig:accuracy redrawn and copied to manuscript/figures/main/ and overleaf_upload/figures/main/ (02:21).
Supersedes the 2 + 2 list (4 000 samples, median 0.013, largest 0.11 at (0,0,pi)).

## tab:app-bilayer16 (lines 2671-2677), PP-NQS (w10) column, top to bottom
2.744(58), 3.246(40), 3.191(15), 2.573(10), 0.599(39), 3.231(43), 3.227(11)
Caption and line 691: keep "8\,000 samples per time step and channel" (undo 4\,000 if already applied).

## line 747
[BILAYER]\,$J$ for the Heisenberg bilayer   ->   $0.024\,J$ for the Heisenberg bilayer

## line 2423 (tab:4x4)
& 0.99999 & [BILAYER] \\   ->   & 0.99999 & 0.024 / 0.10\,$J$ \\

## line 2439
FIND:    the largest single deviations, 0.15\,$J$ at the weak momentum $(\pi/2,0)$ at $J_2/J_1=0.5$ and [BILAYER] for the bilayer, occur where $S(\mathbf k)$ is small.
REPLACE: the largest single deviations are 0.15\,$J$ at the weak momentum $(\pi/2,0)$ at $J_2/J_1=0.5$, where $S(\mathbf k)$ is small, and 0.10\,$J$ at the Goldstone-like line $(\pi,\pi,\pi)$ of the bilayer, of which 0.08\,$J$ comes from the operator truncation (\cref{tab:app-bilayer16}).

## line 754 (optional; the claim still holds -- the one case is this bilayer line)
FIND:    lies within $0.1\,J$ of the reference in all but one case,
REPLACE: lies within $0.1\,J$ of the reference in all but one case, the Goldstone-like line of the bilayer ($0.10\,J$, mostly from truncation),

## Checks (no edit needed)
- Conclusion / line 2439 range 0.013-0.033 J: bilayer 0.024 is inside.
- Line 747 "largest is 0.15(28) J": bilayer max 0.10 < 0.15.
- Line 754 "typical deviation 0.02 J": unchanged.
- Line 2662 (w10 shifts 0.06 and 0.08 J): PP-NQS agrees with PP x exact within errors at every line.
