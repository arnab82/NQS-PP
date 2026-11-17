# NQS ground state + TDVP (time-dependent VMC), 8×8 square Heisenberg (appendix comparison with PP-NQS)

Periodic 8×8 torus (NetKet `Square(8, pbc=True)`, row-major sites; `*_geometry.csv` gives the positions for the momentum
transform), Heisenberg in Pauli units with the Marshall sign rule (does not change C^zz).

Method (`tdvp_corr.py`)
1. Ground state: translation-symmetric complex RBM projected on C4v (`SymmExpSum(RBMSymm)`, α = 8 as in PP-NQS), SR.
2. Excited state Z_c|ψ0⟩ written exactly into the network (visible bias iπ/2 at the source), plus a non-symmetric RBM
   (α_x) for the translation-broken evolving state; all parameters evolve.
3. TDVP, two drivers (both submitted by default): `tdvp` = NetKet TDVP, RK4 (dt = 0.005, code time), holomorphic QGT +
   diagonal shift, `pinv_smooth`; `schmitt` = NetKet TDVPSchmitt, the signal-to-noise regularised solver of Schmitt &
   Heyl, PRL 125, 100503 (2020), used for 2D NQS dynamics by Mendes-Santos et al., PRL 131, 046501 (2023). NetKet drops the global
   phase/norm; the script integrates c' = −i⟨H⟩ − Σ θ'_p⟨O_p⟩ so that C(t) carries the right phase.
4. C^zz_j(t) = e^{iE0 t}⟨Z_jψ0|e^{−iHt}Z_cψ0⟩ from a Monte Carlo overlap estimator at t = 0, 0.05, …, 0.30
   (the PP-NQS output times). Compare with PP-NQS and PP-QMC on the same lattice (local data).
Recorded: ground-state training time, TDVP wall time per step and in total, ⟨H⟩ drift, C_j(t).

Steps on Big Red
```bash
./setup_env.sh                                     # once: venv ~/netket-env with NetKet 3.23 (CPU JAX)
ACCOUNT=r01859 PART=general ./submit_tdvp.sh       # both drivers, one replica each; SEEDS="1 2" for more; DRY=1 to print first
grep -E '^GS|^t =|RESULT' /N/slate/$USER/PP-NQS/benchmarks/tdvp_8x8/logs/tdvp_*.out
```
Copy back: `out_L8_*_corr.csv`, `*_steps.csv`, `*_geometry.csv`, `logs/tdvp_*.out`.
