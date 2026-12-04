# 6×6 J2/J1 = 0.5: re-pool with tasks 25–72 (26 Nov 2026)

Pool: 68 xx / 57 zz tasks (was 24 / 18), 2000 samples each, t ≤ 0.30, rank-2 PSD-Prony, task bootstrap.
Source: paper/Nov26-result/j1j2-projected/6x6_J20.5/c8l4_pp/dyn_cut1e-6_w10/results (old 24/18 files identical).
Old outputs: figure_scripts/protocol_bands/out/bak_pre_thu/. Figure previews: manuscript/figures/preview_6x6_nov26/.

## tab:compare (L742–744)
- `$\omega(\pi,\pi)$ & $0.50(2)$` → `$\omega(\pi,\pi)$ & $0.49(1)$`
- `$\omega(2\pi/3,\pi/3)$ & $1.47(8)$` → `$\omega(2\pi/3,\pi/3)$ & $1.46(6)$`
- `$\omega(\pi,0)$ & $0.89(8)$` → `$\omega(\pi,0)$ & $0.92(4)$`

## L902 (main text)
Find: `and the extracted line, $0.89(8)\,J$, lies close to the lower of them ($0.78\,J$), within $1.4$ standard errors.`
Replace: `and the extracted line, $0.92(4)\,J$, lies between them, $0.14\,J$ above the lower one ($0.78\,J$); this point is window-limited.`

## L1946 (appendix)
`rank 2 returns about 0.89\,$J$` → `rank 2 returns about 0.92\,$J$`

## Appendix table rows (L2902–2910)
```latex
$(2\pi/3,\pi/3)$ & 0.70 & 1.43(9) & 1.46(6) & 1.46 & \multicolumn{4}{l}{1.45, 2.10} \\
$(\pi,0)$ & 0.80 & 0.90(9) & 0.92(4) & 0.91 & \multicolumn{4}{l}{0.78, 1.33} \\
$(\pi,\pi/3)$ & 1.31 & 1.02(3) & 0.98(2) & 0.98 & \multicolumn{4}{l}{--} \\
$(\pi,2\pi/3)$ & 2.41 & 0.92(1) & 0.90(1) & 0.90 & \multicolumn{4}{l}{--} \\
$(\pi,\pi)$ & 4.95 & 0.48(2) & 0.49(1) & 0.49 & \multicolumn{4}{l}{0.50} \\
$(2\pi/3,2\pi/3)$ & 1.35 & 1.46(3) & 1.45(2) & 1.44 & \multicolumn{4}{l}{--} \\
$(\pi/3,\pi/3)$ & 0.33 & 1.06(32) & 1.33(18) & 1.31 & \multicolumn{4}{l}{--} \\
$(0,\pi/3)$ & 0.15 & 1.57(12) & 1.49(10) & 1.51 & \multicolumn{4}{l}{--} \\
$(0,2\pi/3)$ & 0.41 & 1.31(19) & 1.36(13) & 1.34 & \multicolumn{4}{l}{--} \\
```

## L2970–2971 (appendix)
Find: `M 0.49(4) / 0.50(2)\,$J$ (exact 0.50), X 0.84(14) / 0.89(8)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$ 1.39(16) / 1.47(8)\,$J$ (exact 1.45)`
Replace: `M 0.48(2) / 0.49(1)\,$J$ (exact 0.50), X 0.90(9) / 0.92(4)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$ 1.43(9) / 1.46(6)\,$J$ (exact 1.45)`

## L2992–2996 ("What is resolved")
Find: `The six momenta with $S(\mathbf k)\ge0.69$ are resolved (\cref{tab:app-j1j2-05}): the windows agree
within 0.08\,$J$ and the pencil within 0.03\,$J$.`
Replace: `The six momenta with $S(\mathbf k)\ge0.70$ are resolved (\cref{tab:app-j1j2-05}): the windows agree
within 0.04\,$J$ and the pencil within 0.01\,$J$.`

Find: `and X, 0.89(8)\,$J$, lies 0.11\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), within 1.4 standard deviations.`
Replace: `and X, 0.92(4)\,$J$, lies 0.14\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$): the two lines are closer than the resolution of the window, so this point is window-limited.`

Find: `their lines carry errors of 0.2--0.3\,$J$`
Replace: `their lines carry errors of 0.10--0.18\,$J$`
