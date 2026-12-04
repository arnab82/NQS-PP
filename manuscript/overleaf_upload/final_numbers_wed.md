# Final numbers (wed, generated Wed 25 Nov 2026 10:00)

Snapshots (newest first): /Users/arnab/arnab/workspace/NQS-PP-study/paper/Nov25-result/Co-worker, /Users/arnab/arnab/workspace/NQS-PP-study/paper/NOV24-results/own, /Users/arnab/arnab/workspace/NQS-PP-study/paper/NOV24-results/x

## J1–J2 J2/J1 = 0.5, 10×10 (tab:compare, fig:bands-frustrated d, text)

- pool T ≤ 0.30: 561 xx tasks, 380 zz tasks; samples per t:
  samples at t = 0.30: t = 0.30: xx  128200   zz 119200
- pool T ≤ 0.35: 421 xx tasks, 271 zz tasks; samples per t:
  samples at t = 0.35: t = 0.35: xx  103250   zz 108400
- pool T ≤ 0.40: 172 xx tasks, 169 zz tasks; samples per t:
  samples at t = 0.40: t = 0.40: xx   41300   zz 67600

| momentum | t ≤ 0.30 | t ≤ 0.35 | t ≤ 0.40 |
|---|---|---|---|
| (π,π/5) | 0.80(6) | 0.77(5) | 0.78(6) |
| (π,2π/5) | 0.96(4) | 0.93(3) | 0.90(3) |
| (π,3π/5) | 0.94(3) | 0.91(2) | 0.87(2) |
| (π,4π/5) | 0.58(2) | 0.54(2) | 0.51(2) |
| (4π/5,4π/5) | 0.90(3) | 0.86(2) | 0.83(2) |
| (3π/5,3π/5) | 1.54(7) | 1.54(4) | 1.52(4) |
| X=(π,0) | 1.00(10) | 0.97(7) | 0.96(8) |
| (4π/5,0) | 1.04(15) | 1.16(10) | 1.07(10) |
- M (t ≤ 0.40): lowest pole 0.08(6) J with 70 % of the weight
- first moment at M (first_moment_M.py output):
```
3   ss_0.80  exact   16   4.901  0.589  0.000  2.888  0.000  0.536   0.000
4   ss_0.80  ppnqs   36   8.229  0.339  0.008  2.787  0.068  0.096   0.048
5   ss_0.80  ppnqs   64  12.431  0.226  0.014  2.813  0.172 -0.093   0.049
6  j1j2_0.5  exact   16   3.417  0.936  0.000  3.199  0.000  0.865   0.000
7  j1j2_0.5  ppnqs   36   4.885  0.651  0.019  3.182  0.078  0.500   0.024
8  j1j2_0.5  ppnqs  100   6.967  0.462  0.035  3.218  0.235  0.077   0.062
/Users/arnab/miniconda3/envs/pyscf/lib/python3.11/site-packages/numpy/lib/_nanfunctions_impl.py:1997: RuntimeWarning: Degrees of freedom <= 0 for slice.
  var = nanvar(a, axis=axis, dtype=dtype, out=out, ddof=ddof,
/Users/arnab/miniconda3/envs/pyscf/lib/python3.11/site-packages/numpy/lib/_nanfunctions_impl.py:1997: RuntimeWarning: Degrees of freedom <= 0 for slice.
  var = nanvar(a, axis=axis, dtype=dtype, out=out, ddof=ddof,
'created' timestamp seems very low; regarding as unix timestamp
'modified' timestamp seems very low; regarding as unix timestamp
```

## Heisenberg bilayer 2×10×10 vs QMC + SAC 2×20×20 (tab:compare, fig:bands-signfree c,d, text)

- 48 xtx tasks reach 0.30 / 48 ztz tasks reach 0.30
- (π,π,0): PP-NQS 2.52(10) J, QMC 2.34 J
- (π,0,π): PP-NQS 2.96(7) J, QMC 2.87 J
- (π,0,0): PP-NQS 2.95(10) J, QMC 2.83 J
- median ω − ω_QMC = 0.09 J over 28 momenta; 26 within 0.24 J; outside: (0.2π,0.0π,0π) -0.84(0.46), (0.6π,0.0π,0π) -0.61(0.61)

## J1–J2 J2/J1 = 0.3, 8×8 (tab:compare, fig:bands-frustrated b, text)

- tasks reaching t = 0.30 (tasks, samples): {'xtx': (176, 88000), 'ztz': (174, 87000)}
- X: 1.03(21) J, S(k) = 0.692
- Σ=(π/2,π/2): 2.30(38) J, S(k) = 0.663
- (3π/4,π/4): 1.43(12) J, S(k) = 0.688
- M: 0.08(9) J, S(k) = 12.405
- S(M)/N = 0.0485 (spin normalization, as fig:fss b,d; Pauli /4)

## J1–J2 J2/J1 = 0.2, 8×8 (tab:compare, fig:bands-frustrated a, text)

- tasks reaching t = 0.30 (tasks, samples): {'xtx': (210, 105000), 'ztz': (208, 104000)}
- X: 1.35(18) J, S(k) = 0.661
- Σ=(π/2,π/2): 2.16(10) J, S(k) = 0.699
- (π,π/2): 1.77(4) J, S(k) = 1.232
- M: 0.12(1) J, S(k) = 13.856
- S(M)/N = 0.0541 (spin normalization, as fig:fss b,d; Pauli /4)

## fig:accuracy (16-site lattices)

- systems: {'j1j2_02_4': 5, 'j1j2_03_4': 5, 'j1j2_05_4': 5, 'sq4': 5, 'tbil16': 7, 'tfim4': 6}
- S(k) ≥ 0.5: 28 momenta, median 0.017 J, 27 within 0.1 J, largest 0.101 J (tbil16)
- S(k) < 0.5: 5 momenta, median 0.041 J, largest 0.151 J (j1j2_05_4, S = 0.26, σ = 0.28)
- j1j2_02_4: median 0.018 J, largest 0.052 J
- j1j2_03_4: median 0.013 J, largest 0.041 J
- j1j2_05_4: median 0.015 J, largest 0.151 J
- tbil16: median 0.024 J, largest 0.101 J
- tfim4: median 0.033 J, largest 0.051 J
- sq4: median 0.015 J, largest 0.023 J

## Log
```
finalize wed: Wed 25 Nov 10:00
[j10] skipped
[bil] skipped
[j203] skipped
[j202] skipped
[acc] skipped
[figs] skipped
```
