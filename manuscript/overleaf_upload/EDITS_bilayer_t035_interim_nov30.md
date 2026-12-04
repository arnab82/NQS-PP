# Bilayer 2x10x10 at t <= 0.35, 21 xx / 21 zz: find -> replace list (30 Nov)

Upload first: upload_figures_nov30/main/fig_bands_signfree.pdf and upload_figures_nov30/bilayer-heis/fig_bilayer_sizes.pdf
(replace the 29 Nov versions). To be updated again when all xx tasks are in.

Data: 21 xx and 21 zz tasks (matching task ids) reaching t = 0.35, 500 samples each -> 10 500 samples per channel.
Fits: figure_scripts/protocol_bands/out/bak_bil035_x21z21_1130/ (also the active out/poles/bil10iso035_*).
Line numbers are from the local mirror Nov27-overleaf.tex (28 Nov). If your Overleaf has moved, search for the FIND text.
The main text stays qualitative: the numbers for the two outlying momenta go to the appendix (edit 10).
XX = retained norm at t = 0.35, still to come from the wnorm job.

## Main text

### 1. tab:compare, L742-745

FIND     $2.52(10)$      REPLACE  $2.56(10)$
FIND     $2.96(7)$       REPLACE  $2.94(7)$
FIND     $2.95(10)$      REPLACE  $2.91(18)$
FIND     & & median $\omega-\omega_{\rm QMC}$ & $0.09$ & -- & \\
REPLACE  & & median $\omega-\omega_{\rm QMC}$ & $0.05$ & -- & \\
(Only the 2.95(10) in the table row; the 2.95(10) at L2700 stays, it is the t <= 0.30 value.)

### 2. tab:compare caption, L760

FIND     obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.40$ for the $10\times10$ lattice
REPLACE  obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.35$ for the $2\times10\times10$ bilayer, $t\le0.40$ for the $10\times10$ lattice

### 3. Fig. 4 caption, L801

FIND     the bilayer ($2\times10\times10$, $(2C_{xx}+C_{zz})/3$ on $t\le0.30$, $24\,000$ samples per channel)
REPLACE  the bilayer ($2\times10\times10$, $(2C_{xx}+C_{zz})/3$ on $t\le0.35$, $10\,500$ samples per channel)

### 4. Fig. 4 caption, L803

FIND     is drawn at its fitted value, $0.05(2)\,J$,
REPLACE  is drawn at its fitted value, $0.07(1)\,J$,

### 5. Fig. 4 caption, L806 (last sentence of the bilayer part)

FIND     At $(\pi/5,0,0)$ and $(3\pi/5,0,0)$, where $S(\mathbf k)$ is small ($0.28$ and $0.40$), the line is window-limited, with bootstrap errors of $0.46$ and $0.61\,J$.
REPLACE  At $(\pi/5,0,0)$, where $S(\mathbf k)$ is small, the line is sampling-limited.
Why: (3pi/5,0,0) now sits on QMC, 2.51(17) against 2.52. (pi/5,0,0) at the same window moves with the pooled tasks
(0.39, 0.57, 0.75, 1.02 J for different pools; QMC 1.10), and resampling the zz tasks splits the replicas between ~0.3 and ~1.0 J.

### 6. L863-864

FIND     Along the path, PP-NQS lies a median $0.09\,J$ above the QMC values (\cref{tab:compare}).
REPLACE  Along the path, PP-NQS lies a median $0.05\,J$ above the $2\times20\times20$ QMC values (\cref{tab:compare}), comparable to the uncertainty of the QMC peak positions, which Ref.~\cite{Lohofer2015} estimates at about $0.07\,J$.
FIND     this shift conflates two contributions
REPLACE  the remaining offsets conflate two contributions
Why: Lohofer et al. give the uncertainty of their peak positions by the symbol size in their Fig. 3 (2.9 pt symbols on
a 19.5 pt per J scale, about +-0.07 J). "Comparable to", not "within": the two lattices differ (2x10x10 vs 2x20x20), so
the comparison stays qualitative. Larger offsets such as the optical gap (+0.22 J) still need the two reasons in
L864-865, the window bias and the size difference; L864 already names the size difference, so it stays as is apart
from "the remaining offsets".

### 7. L866

FIND (the whole line)
All momenta but two agree with QMC within $0.24\,J$. The exceptions lie next to $\Gamma$ in the $k_z=0$ channel, where $S(\mathbf k)$ is small and the window is short: at $(\pi/5,0,0)$ the line, $0.26(46)\,J$ against $1.10\,J$, completes only a fraction of an oscillation within $t\le0.30$, and at $(3\pi/5,0,0)$, $1.91(61)\,J$ against $2.52\,J$, two lines share the weight; both are window-limited and lie within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
REPLACE
All momenta but two lie within $0.24\,J$ of the larger-lattice QMC line. Next to $\Gamma$ in the $k_z=0$ channel, at $(\pi/5,0,0)$, $S(\mathbf k)$ is small and the line changes with the set of pooled samples, so this momentum is sampling-limited. At $(4\pi/5,4\pi/5,\pi)$ two lines share the weight and the window is too short to separate them; the lower line lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
Why: (pi/5,0,0) 0.57(34) vs 1.10 (1.6 sigma, but the bootstrap is two-valued); (4pi/5,4pi/5,pi) 0.88(37) vs 1.52 (1.7 sigma).

### 8. L869

FIND     From $2\times8\times8$ to $2\times10\times10$, the optical minimum and the line at $(\pi,0,\pi)$ both shift toward the larger-lattice QMC values, although the changes are within the statistical uncertainties (\cref{app:sys-bilayer}).
REPLACE  From $2\times8\times8$ to $2\times10\times10$, both at $t\le0.35$, the optical minimum and the line at $(\pi,0,\pi)$ agree within their statistical uncertainties (\cref{app:sys-bilayer}).
Why: at t <= 0.35, (pi,pi,0) is 2.56(9) on 8x8 and 2.56(10) on 10x10; (pi,0,pi) 2.84(8) and 2.94(7) (QMC 2.87),
so (pi,0,pi) no longer moves toward QMC.

## Appendix

### 9. fig:bilayer-sizes caption, L2751

FIND     (c, f) $2\times10\times10$, $C_{\rm iso}$, $24\,000$ samples per channel, $t\le0.30$.
REPLACE  (c, f) $2\times10\times10$, $C_{\rm iso}$, $10\,500$ samples per channel, $t\le0.35$.

### 10. app:sys-bilayer, "Acoustic and optical bands" paragraph

L2693
FIND     \paragraph{Acoustic and optical bands.} The production window is $t\le0.30$ (retained norm $98.3\,\%$).
REPLACE  \paragraph{Acoustic and optical bands.} On $2\times8\times8$ the production window is $t\le0.30$ (retained norm $98.3\,\%$).

INSERT after L2702 (after the 6x6 sentence that ends "...against 2.83, 2.34, 2.87 and 2.31\,$J$.")
On $2\times10\times10$ the bands are fitted on $t\le0.35$ (retained norm XX\,\%). All momenta but two lie within $0.24\,J$ of QMC on $2\times20\times20$ sites \cite{Lohofer2015}, and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$. At $(\pi/5,0,0)$, where $S(\mathbf k)=0.21$, the line is $0.57(34)\,J$ against $1.10\,J$; it depends on which tasks are pooled (between about $0.4$ and $1.0\,J$ at the same window), and the bootstrap replicas fall into two groups near $0.3$ and $1.0\,J$, so the quoted error understates the uncertainty. At $(4\pi/5,4\pi/5,\pi)$ the line is $0.88(37)\,J$ against $1.52\,J$, and it shares the weight with a line at $1.90\,J$ ($76\,\%$).

### 11. Window rule: depends on XX

If XX >= 98 %:
  L684   FIND     We use \(t\le0.35\) for the \(10\times10\) square-lattice Heisenberg model
         REPLACE  We use \(t\le0.35\) for the \(10\times10\) square-lattice Heisenberg model and the \(2\times10\times10\) bilayer
  L1937  FIND     The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule;
         REPLACE  The exceptions are the $10\times10$ square-lattice Heisenberg model and the $2\times10\times10$ bilayer, fitted to $t\le0.35$ within the rule;
  L1572  add after "for \(8\times8\) at \(J_2/J_1=0.3\), 0.9875 and 0.9643.":
         For the \(2\times10\times10\) bilayer it is XX at \(t=0.35\).
If XX < 98 % (more likely, since the bilayer already has the lowest norm at t = 0.30):
  L684   FIND     and \(8\times8\) at \(J_2/J_1=0.3\), which retain \(96.5\,\%\) and \(96.4\,\%\), respectively.
         REPLACE  and \(8\times8\) at \(J_2/J_1=0.3\), which retain \(96.5\,\%\) and \(96.4\,\%\), and \(t\le0.35\) for the \(2\times10\times10\) bilayer, which retains XX\,\%.
  L1937  FIND     and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$ below the norm threshold
         REPLACE  and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold
  L2422  FIND     The exceptions are $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$ ($t\le0.40$, norm $96.5$ and $96.4\,\%$).
         REPLACE  The exceptions are $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$ ($t\le0.40$, norm $96.5$ and $96.4\,\%$), and the $2\times10\times10$ bilayer ($t\le0.35$, norm XX\,\%).
  L1572  same added sentence as above.

## Other figures updated 29 Nov (upload_figures_nov29): caption edits; skip any you already made

### 12. fig_accuracy_row: dashed guide added in panel (b), L722

  FIND     (b)~Absolute deviation against the static structure factor $S(\mathbf k)$ of the same momentum.}
  REPLACE  (b)~Absolute deviation against the static structure factor $S(\mathbf k)$ of the same momentum; dashed: $\propto S(\mathbf k)^{-1/2}$, the scaling of the sampling error (\cref{sec:variance}).}

### 13. fig_bands_j1j2: y axis now ends at 2.6 J, no grey markers, L847

  FIND     a second line at $2.3$--$2.7\,J$ carries
  REPLACE  a second line at $2.3$--$2.7\,J$, at the top of the plotted range, carries
  (The caption never mentioned the grey markers, so nothing else to remove.)

### 14. fig_fss_noss: panels (b)-(d) now on one vertical scale, L887 (end of the caption)

  FIND     open symbols: exact $4\times4$ ground state, filled: PP-NQS (bootstrap errors).}
  REPLACE  open symbols: exact $4\times4$ ground state, filled: PP-NQS (bootstrap errors). Panels (b)--(d) share the vertical scale.}

### 15. fig_bilayer_8x8: panel titles now "optical channel, k_z = 0" / "acoustic channel, k_z = pi", L2734

  FIND     (a, b) Lowest line along $\Gamma$--X--M--$\Gamma$ in the $k_z=0$ and $k_z=\pi$
channels:
  REPLACE  (a, b) Lowest line along $\Gamma$--X--M--$\Gamma$ in the optical ($k_z=0$) and acoustic ($k_z=\pi$)
channels:
  (The FIND spans the line break after "$k_z=\pi$"; same naming as L858, gapless acoustic branch at k_z = pi.)

### 16. fig_j1j2_03_sizes (final 8x8 J2 = 0.3 pool) and fig_window_norm (8x8 J2 = 0.3 norm curve to t = 0.40)

  No caption change: L2972 already says "(c): $t\le0.40$", and the L2411 caption already lists
  "$8\times8$ at $J_2/J_1=0.3$" among the operators followed to t = 0.40.
  When the bilayer t = 0.35 norm is known, fig_window_norm (a) gets the bilayer curve to t = 0.35 and its caption
  the bilayer in that list.

## No change

L2700: "The $2\times10\times10$ lattice gives a single line at the same window, 2.95(10)\,$J$" refers to t <= 0.30 and is still right.
