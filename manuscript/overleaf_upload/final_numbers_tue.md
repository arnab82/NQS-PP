# Final numbers (tue, generated Tue 24 Nov 2026 10:57)

Snapshots (newest first): /Users/arnab/arnab/workspace/NQS-PP-study/paper/NOV24-results/x

## J1–J2 J2/J1 = 0.5, 10×10 (tab:compare, fig:bands-frustrated d, text)

- pool T ≤ 0.30: 442 xx tasks, 368 zz tasks; samples per t:
  samples at t = 0.30: t = 0.30: xx   96300   zz 114400
- pool T ≤ 0.35: 294 xx tasks, 257 zz tasks; samples per t:
  samples at t = 0.35: t = 0.35: xx   72700   zz 102800
- pool T ≤ 0.40: 113 xx tasks, 152 zz tasks; samples per t:
  samples at t = 0.40: t = 0.40: xx   27650   zz 60800

| momentum | t ≤ 0.30 | t ≤ 0.35 | t ≤ 0.40 |
|---|---|---|---|
| (π,π/5) | 0.83(7) | 0.81(6) | 0.79(6) |
| (π,2π/5) | 0.96(4) | 0.94(3) | 0.89(4) |
| (π,3π/5) | 0.95(3) | 0.93(2) | 0.89(2) |
| (π,4π/5) | 0.58(2) | 0.54(2) | 0.51(3) |
| (4π/5,4π/5) | 0.88(2) | 0.86(2) | 0.82(3) |
| (3π/5,3π/5) | 1.55(7) | 1.52(4) | 1.49(4) |
| X=(π,0) | 1.01(12) | 0.95(9) | 0.91(10) |
| (4π/5,0) | 1.09(17) | 1.16(10) | 1.10(12) |
- M (t ≤ 0.40): lowest pole 0.06(7) J with 67 % of the weight
- first moment at M (first_moment_M.py output):
```
3   ss_0.80  exact   16   4.901  0.589  0.000  2.888  0.000  0.536   0.000
4   ss_0.80  ppnqs   36   8.229  0.339  0.008  2.787  0.068  0.096   0.048
5   ss_0.80  ppnqs   64  12.431  0.226  0.014  2.813  0.172 -0.093   0.049
6  j1j2_0.5  exact   16   3.417  0.936  0.000  3.199  0.000  0.865   0.000
7  j1j2_0.5  ppnqs   36   4.885  0.651  0.019  3.182  0.078  0.500   0.024
8  j1j2_0.5  ppnqs  100   6.990  0.425  0.044  2.973  0.304  0.058   0.075
/Users/arnab/miniconda3/envs/pyscf/lib/python3.11/site-packages/numpy/lib/_nanfunctions_impl.py:1997: RuntimeWarning: Degrees of freedom <= 0 for slice.
  var = nanvar(a, axis=axis, dtype=dtype, out=out, ddof=ddof,
/Users/arnab/miniconda3/envs/pyscf/lib/python3.11/site-packages/numpy/lib/_nanfunctions_impl.py:1997: RuntimeWarning: Degrees of freedom <= 0 for slice.
  var = nanvar(a, axis=axis, dtype=dtype, out=out, ddof=ddof,
'created' timestamp seems very low; regarding as unix timestamp
'modified' timestamp seems very low; regarding as unix timestamp
```

## Heisenberg bilayer 2×10×10 vs QMC + SAC 2×20×20 (tab:compare, fig:bands-signfree c,d, text)

- 37 xtx tasks reach 0.30 / 41 ztz tasks reach 0.30
- (π,π,0): PP-NQS 2.54(10) J, QMC 2.34 J
- (π,0,π): PP-NQS 2.89(7) J, QMC 2.87 J
- (π,0,0): PP-NQS 2.97(11) J, QMC 2.83 J
- median ω − ω_QMC = 0.11 J over 21 momenta; 20 within 0.24 J; outside: (0.0π,0.0π,1π) -1.43(0.83)

## J1–J2 J2/J1 = 0.3, 8×8 (tab:compare, fig:bands-frustrated b, text)

- tasks reaching t = 0.30 (tasks, samples): {'xtx': (80, 40000), 'ztz': (101, 50500)}
- X: 1.02(26) J, S(k) = 0.684
- Σ=(π/2,π/2): 1.48(34) J, S(k) = 0.659
- (3π/4,π/4): 1.45(16) J, S(k) = 0.694
- M: 0.08(25) J, S(k) = 12.396
- S(M)/N = 0.0484 (spin normalization, as fig:fss b,d; Pauli /4)

## J1–J2 J2/J1 = 0.2, 8×8 (tab:compare, fig:bands-frustrated a, text)

- tasks reaching t = 0.30 (tasks, samples): {'xtx': (130, 65000), 'ztz': (132, 66000)}
- X: 1.26(25) J, S(k) = 0.673
- Σ=(π/2,π/2): 2.17(13) J, S(k) = 0.696
- (π,π/2): 1.77(5) J, S(k) = 1.255
- M: 0.13(2) J, S(k) = 13.816
- S(M)/N = 0.0540 (spin normalization, as fig:fss b,d; Pauli /4)

## fig:accuracy (16-site lattices)

- systems: {'j1j2_02_4': 5, 'j1j2_03_4': 5, 'j1j2_05_4': 5, 'sq4': 5, 'tbil16': 7, 'tfim4': 6}
- S(k) ≥ 0.5: 28 momenta, median 0.020 J, 27 within 0.1 J, largest 0.236 J (tbil16)
- S(k) < 0.5: 5 momenta, median 0.052 J, largest 0.247 J (tbil16, S = 0.28, σ = 0.11)
- j1j2_02_4: median 0.018 J, largest 0.052 J
- j1j2_03_4: median 0.013 J, largest 0.041 J
- j1j2_05_4: median 0.015 J, largest 0.151 J
- tbil16: median 0.025 J, largest 0.247 J
- tfim4: median 0.033 J, largest 0.051 J
- sq4: median 0.015 J, largest 0.023 J
- acc_tbilayer16:
```
tbilayer16: PP-NQS 7 xx / 6 zz tasks; |C - exact| median 0.0085
lowest line (J), rank-2 spectral fit, t <= 0.30:
  (0,0,π)      S 0.283  exact 2.773  PPxexact 2.403  PP-NQS 2.526(0.109)
  X, k_z=0     S 0.551  exact 3.230  PPxexact 3.229  PP-NQS 3.255(0.020)
  X, k_z=π     S 0.806  exact 3.218  PPxexact 3.199  PP-NQS 3.178(0.011)
  M, k_z=0     S 1.397  exact 2.598  PPxexact 2.601  PP-NQS 2.591(0.008)
  M, k_z=π     S 6.181  exact 0.700  PPxexact 0.449  PP-NQS 0.464(0.118)
  (π/2,π/2,0)  S 0.551  exact 3.238  PPxexact 3.237  PP-NQS 3.244(0.016)
  (π/2,π/2,π)  S 0.806  exact 3.237  PPxexact 3.213  PP-NQS 3.214(0.008)
```

## Log
```
finalize tue: Tue 24 Nov 10:55
[j10] skipped
[bil] skipped
[j203]
j203: 216 task files from 2 folders -> paper/FINAL-tue/pooled/j1j2_8x8_J20.3/results; reaching t = 0.30: {'xtx': (80, 40000), 'ztz': (101, 50500)}
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 protocol_bands.py run j1j2_03_8  (cwd manuscript/figure_scripts/protocol_bands)
[j202] skipped
[acc] skipped
[figs]
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 paper_figures_main.py signfree bands_j1j2 accuracy accuracy_row fss3 ss_appendix  (cwd manuscript/figure_scripts/protocol_bands)
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 superres/first_moment_M.py  (cwd manuscript/figure_scripts/protocol_bands)
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 -c import fig_lattices as f; f.main_fig(); f.ss_fig()  (cwd manuscript/figure_scripts/protocol_bands)
   staged figures/main/fig_lattices.pdf (Tue 10:57)
   staged figures/main/fig_bands_signfree.pdf (Tue 10:56)
   staged figures/main/fig_bands_j1j2.pdf (Tue 10:56)
   staged figures/main/fig_accuracy.pdf (Tue 10:56)
   staged figures/main/fig_accuracy_row.pdf (Tue 10:56)
   staged figures/main/fig_fss_noss.pdf (Tue 10:56)
   staged figures/appendix/fig_ss_lattice.pdf (Tue 10:57)
   staged figures/appendix/fig_ss_bands.pdf (Tue 10:56)
   staged figures/appendix/fig_first_moment_M.pdf (Tue 10:57)
```
