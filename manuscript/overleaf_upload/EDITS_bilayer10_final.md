# 2x10x10 bilayer, FINAL (all 48 + 48 tasks, 24 000 samples per channel, t <= 0.30) -- for overleaf-NOv25.tex, 25 Nov
Figure: figures/main/fig_bands_signfree.pdf (every momentum as fitted; M at k_z = pi at its value 0.049 J).

## line 776 (fig:bands-signfree caption)
FIND:    the bilayer (\draftnote{$2\times10\times10$, $(2C_{xx}+C_{zz})/3$ on $t\le0.30$, provisional until the remaining tasks are pooled}),
REPLACE: the bilayer ($2\times10\times10$, $(2C_{xx}+C_{zz})/3$ on $t\le0.30$, $24\,000$ samples per channel),

## line 778
FIND:    Open markers at zero frequency are not extracted lines: at $\Gamma$ the singlet has no weight, and in the $k_z=\pi$ bilayer channel the lowest pole at $(\pi,\pi,\pi)$, the Goldstone mode, lies at $\omega\le0.05\,J$.
REPLACE: Open markers at zero frequency are not extracted lines: at $\Gamma$ the singlet has no weight. In the $k_z=\pi$ bilayer channel the Goldstone mode at $(\pi,\pi,\pi)$ is drawn at its fitted value, $0.05(2)\,J$, against $0.04\,J$ from QMC on $2\times20\times20$ sites.

## line 781
FIND:    At $(0,0,\pi)$ and $(\pi/5,0,0)$, where $S(\mathbf k)$ is small and the $t\le0.30$ fit is unstable, the symbol shows the median of the task bootstrap on $t\le0.25$ and the bar its 16--84\,\% range; $(\pi/5,0,0)$, next to $\Gamma$, remains window-limited.
REPLACE: At $(\pi/5,0,0)$ and $(3\pi/5,0,0)$, where $S(\mathbf k)$ is small ($0.28$ and $0.40$), the line is window-limited, with bootstrap errors of $0.46$ and $0.61\,J$.

## line 776, start of the sentence (figure now has no error bars, like the QMC references)
FIND:    Violet symbols show the PP-NQS line with bootstrap errors, from
REPLACE: Violet symbols show the PP-NQS line, from

## tab:compare, lines 718-721
2.54(10) -> 2.52(10);  2.89(7) -> 2.96(7);  2.97(11) -> 2.95(10);  median 0.11 -> 0.09
## line 737 (tab:compare caption): delete the whole line
Bilayer: \draftnote{$2\times10\times10$, $t\le0.30$, provisional until the remaining tasks are pooled}.

## line 838
FIND:    PP-NQS lies a median $0.11\,J$ above the QMC values
REPLACE: PP-NQS lies a median $0.09\,J$ above the QMC values

## line 841
FIND:    All momenta but one agree with QMC within $0.24\,J$. The exception, $(0,0,\pi)$, is sampling-limited: on $t\le0.30$ the bootstrap replicas split between two poles, while on $t\le0.25$ the line is $2.35\,J$ ($16$--$84\,\%$ range $2.16$--$2.53\,J$) against $2.31\,J$ from QMC (\cref{app:sys-bilayer}).
REPLACE: All momenta but two agree with QMC within $0.24\,J$. The exceptions lie next to $\Gamma$ in the $k_z=0$ channel, where $S(\mathbf k)$ is small: at $(\pi/5,0,0)$ the line, $0.26(46)\,J$ against $1.10\,J$, is sampling-limited, and at $(3\pi/5,0,0)$, $1.91(61)\,J$ against $2.52\,J$, two lines share the weight; both lie within $2\sigma$ of QMC (\cref{app:sys-bilayer}).

## lines 2660 and 2721
2.97(11) -> 2.95(10)   (2x10x10 value at (pi,0,0), t <= 0.30)

Numbers: 28 momenta on Gamma-X-M-Gamma in both channels (Goldstone (pi,pi,pi) excluded), median omega - omega_QMC = +0.09 J, 26 within 0.24 J.
(0,0,pi) is now 2.24(45) J vs QMC 2.31 J. Earlier 0.11 J / "21 momenta" missed the Gamma-X line (lookup bug in finalize.py, fixed).
