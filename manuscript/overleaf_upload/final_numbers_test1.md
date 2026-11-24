# Final numbers (test1, generated Mon 23 Nov 2026 19:34)

Snapshots (newest first): /Users/arnab/arnab/workspace/NQS-PP-study/paper/NOV24-results, /Users/arnab/arnab/workspace/NQS-PP-study/paper/NOV-23-TUSHAR

## J1–J2 J2/J1 = 0.5, 10×10 (tab:compare, fig:bands-frustrated d, text)

- pool T ≤ 0.30: 418 xx tasks, 368 zz tasks; samples per t:
  samples at t = 0.30: t = 0.30: xx   90300   zz 114400
- pool T ≤ 0.35: 250 xx tasks, 257 zz tasks; samples per t:
  samples at t = 0.35: t = 0.35: xx   61700   zz 102800
- pool T ≤ 0.40: 74 xx tasks, 152 zz tasks; samples per t:
  samples at t = 0.40: t = 0.40: xx   17900   zz 60800

| momentum | t ≤ 0.30 | t ≤ 0.35 | t ≤ 0.40 |
|---|---|---|---|
| (π,π/5) | 0.81(8) | 0.82(5) | 0.80(7) |
| (π,2π/5) | 0.95(4) | 0.95(4) | 0.88(6) |
| (π,3π/5) | 0.95(3) | 0.93(2) | 0.90(3) |
| (π,4π/5) | 0.59(2) | 0.54(2) | 0.51(4) |
| (4π/5,4π/5) | 0.89(2) | 0.86(2) | 0.84(3) |
| (3π/5,3π/5) | 1.54(9) | 1.51(5) | 1.50(5) |
| X=(π,0) | 1.01(13) | 0.92(11) | 0.80(15) |
| (4π/5,0) | 1.04(19) | 1.13(16) | 1.07(20) |
- M (t ≤ 0.40): lowest pole -0.07(14) J with 55 % of the weight
- first moment at M (first_moment_M.py output):
```
3   ss_0.80  exact   16   4.901  0.589  0.000  2.888  0.000  0.536   0.000
4   ss_0.80  ppnqs   36   8.229  0.339  0.008  2.787  0.068  0.096   0.048
5   ss_0.80  ppnqs   64  12.431  0.226  0.014  2.813  0.172 -0.093   0.049
6  j1j2_0.5  exact   16   3.417  0.936  0.000  3.199  0.000  0.865   0.000
7  j1j2_0.5  ppnqs   36   4.885  0.651  0.019  3.182  0.078  0.500   0.024
8  j1j2_0.5  ppnqs  100   6.981  0.419  0.039  2.925  0.263 -0.075   0.144
/Users/arnab/miniconda3/envs/pyscf/lib/python3.11/site-packages/numpy/lib/_nanfunctions_impl.py:1997: RuntimeWarning: Degrees of freedom <= 0 for slice.
  var = nanvar(a, axis=axis, dtype=dtype, out=out, ddof=ddof,
/Users/arnab/miniconda3/envs/pyscf/lib/python3.11/site-packages/numpy/lib/_nanfunctions_impl.py:1997: RuntimeWarning: Degrees of freedom <= 0 for slice.
  var = nanvar(a, axis=axis, dtype=dtype, out=out, ddof=ddof,
'created' timestamp seems very low; regarding as unix timestamp
'modified' timestamp seems very low; regarding as unix timestamp
```

## Heisenberg bilayer 2×10×10 vs QMC + SAC 2×20×20 (tab:compare, fig:bands-signfree c,d, text)

- 19 xtx tasks reach 0.30 / 27 ztz tasks reach 0.30
- (π,π,0): PP-NQS 2.52(10) J, QMC 2.34 J
- (π,0,π): PP-NQS 2.93(17) J, QMC 2.87 J
- (π,0,0): PP-NQS 2.94(13) J, QMC 2.83 J
- median ω − ω_QMC = 0.12 J over 20 momenta; 18 within 0.24 J; outside: (1.0π,0.2π,0π) +0.25(0.11), (0.0π,0.0π,1π) +0.35(0.80)

## J1–J2 J2/J1 = 0.3, 8×8 (tab:compare, fig:bands-frustrated b, text)

- tasks reaching t = 0.30 (tasks, samples): {'xtx': (68, 34000), 'ztz': (68, 34000)}
- X: 0.9(3) J, S(k) = 0.692
- Σ=(π/2,π/2): 1.3(3) J, S(k) = 0.654
- (3π/4,π/4): 1.51(16) J, S(k) = 0.693
- M: 0.1(2) J, S(k) = 12.339
- S(M)/N = 0.193

## fig:accuracy (16-site lattices)

- systems: {'j1j2_02_4': 5, 'j1j2_03_4': 5, 'j1j2_05_4': 5, 'sq4': 5, 'tfim4': 6}
- S(k) ≥ 0.5: 22 momenta, median 0.017 J, 22 within 0.1 J, largest 0.083 J (j1j2_05_4)
- S(k) < 0.5: 4 momenta, median 0.047 J, largest 0.228 J (j1j2_05_4, S = 0.26, σ = 0.29)
- j1j2_02_4: median 0.018 J, largest 0.052 J
- j1j2_03_4: median 0.013 J, largest 0.041 J
- j1j2_05_4: median 0.011 J, largest 0.228 J
- tfim4: median 0.033 J, largest 0.051 J
- sq4: median 0.015 J, largest 0.023 J

## Log
```
finalize test1: Mon 23 Nov 19:07
[j10]
j10: 1 new results folders: arnab/workspace/NQS-PP-study/paper/NOV24-results/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 j1j2_10_preview_cluster.py  (cwd manuscript/figure_scripts/protocol_bands/j1j2)
   T0.30: 418 xx tasks, 368 zz tasks; samples per t:
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 j1j2_10_preview_cluster.py  (cwd manuscript/figure_scripts/protocol_bands/j1j2)
   T0.35: 250 xx tasks, 257 zz tasks; samples per t:
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 j1j2_10_preview_cluster.py  (cwd manuscript/figure_scripts/protocol_bands/j1j2)
   T0.40: 74 xx tasks, 152 zz tasks; samples per t:
[bil]
bil: 55 task files from 2 folders -> paper/FINAL-test1/pooled/bilayer_10x10/results; reaching t = 0.30: {'xtx': (19, 9500), 'ztz': (27, 13500)}
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 bilayer_10_iso030.py  (cwd manuscript/figure_scripts/bilayer_analysis)
[j203]
j203: 137 task files from 2 folders -> paper/FINAL-test1/pooled/j1j2_8x8_J20.3/results; reaching t = 0.30: {'xtx': (68, 34000), 'ztz': (68, 34000)}
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 protocol_bands.py run j1j2_03_8  (cwd manuscript/figure_scripts/protocol_bands)
[acc]
acc: 4x4 J2 = 0.5 complete tasks: 8 ([1, 2, 3, 4, 5, 6, 7, 8])
acc: 16-site bilayer not finished (cmp16_tbilayer/done missing) -- figure without it
[figs]
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 paper_figures_main.py signfree bands_j1j2 accuracy accuracy_row fss3 ss_appendix  (cwd manuscript/figure_scripts/protocol_bands)
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 superres/first_moment_M.py  (cwd manuscript/figure_scripts/protocol_bands)
$ /Users/arnab/miniconda3/envs/pyscf/bin/python3 -c import fig_lattices as f; f.main_fig(); f.ss_fig()  (cwd manuscript/figure_scripts/protocol_bands)
   staged figures/main/fig_lattices.pdf (Mon 19:34)
   staged figures/main/fig_bands_signfree.pdf (Mon 19:33)
   staged figures/main/fig_bands_j1j2.pdf (Mon 19:33)
   staged figures/main/fig_accuracy.pdf (Mon 19:33)
   staged figures/main/fig_accuracy_row.pdf (Mon 19:33)
   staged figures/main/fig_fss_noss.pdf (Mon 19:33)
   staged figures/appendix/fig_ss_lattice.pdf (Mon 19:34)
   staged figures/appendix/fig_ss_bands.pdf (Mon 19:33)
   staged figures/appendix/fig_first_moment_M.pdf (Mon 19:34)
```
