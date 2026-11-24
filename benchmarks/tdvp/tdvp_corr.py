#!/usr/bin/env python3
"""tdvp_corr.py -- the "NQS ground state + TDVP time evolution" alternative to PP-NQS (appendix comparison).

C^zz_j(t) = <psi0| Z_c(t) Z_j |psi0> = e^{i E0 t} <Z_j psi0 | e^{-iHt} | Z_c psi0>   (H real symmetric, psi0 real up to phase)
so one evolution of |psi(t)> = e^{-iHt} Z_c|psi0> gives every j.  Only the zz channel is used: NetKet's Heisenberg operator
with sign_rule applies the Marshall rotation, which commutes with Z, so C^zz is unchanged.

Steps
  1. psi0: translation-symmetric complex RBM projected on the point group (SymmExpSum(RBMSymm)), trained with SR
     (exact sums with FULLSUM=1, Monte Carlo otherwise).
  2. Evolution ansatz: log psi = log psi0_sym(x) + sum_i a_i x_i + log RBM_extra(x). With a_c = i pi/2 the start is exactly
     i Z_c psi0 (x_c = +-1); the extra non-symmetric RBM (alpha_x, small random weights) gives the freedom the
     translation-broken state needs.  All parameters evolve.
  3. TDVP (netket.experimental.driver.TDVP, RK4, holomorphic QGT + diag shift, pinv_smooth).  NetKet's TDVP does not
     evolve the global phase/norm, so it is tracked: c' = -i<H> - sum_p theta'_p <O_p>, integrated step by step.
  4. C_j(t) = e^{iE0 t} e^{c(t)} <Z_j psi0|psi_theta(t)> / (i ||psi_theta(0)||...)  (exact sums at L=4; overlap estimator
     otherwise) compared with exact dynamics (L=4) at the PP output times.

  python tdvp_corr.py L J2 alpha alpha_x dt tmax nsamples(0 = full sums) diag_shift [gs_iters] [seed]
Output (CSV, prefix out_L{L}_J2{J2}_dt{dt}_ns{ns}): *_corr.csv (t, site, re, im, exact_re, exact_im),
*_steps.csv (t, energy, fidelity_vs_exact, wall_s), and a RESULT line.
"""
import sys, time, os
import numpy as np
import jax, jax.numpy as jnp
import flax.linen as nn
import netket as nk
import netket.experimental as nkx
from scipy.sparse.linalg import expm_multiply

L, J2, alpha, alpha_x = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
dt, tmax, ns, dshift = float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7]), float(sys.argv[8])
gs_iters = int(sys.argv[9]) if len(sys.argv) > 9 else 600
seed = int(sys.argv[10]) if len(sys.argv) > 10 else 1
FULL = ns == 0
N = L * L; c = 0                                   # source site (0-based)
# EVO_SEED (2026-11-18): independent repeats of the EVOLUTION from one cached ground state (seed `seed`), the analogue of
# independent PP-NQS tasks on one state; only the evolution sampler and the extra-RBM initialisation change.
evo_seed = int(os.environ["EVO_SEED"]) if os.environ.get("EVO_SEED") else None
tag = f"out_L{L}_J2{J2}_dt{dt}_ns{ns}_{os.environ.get('DRIVER', 'tdvp').lower()}" + (f"_e{evo_seed}" if evo_seed is not None else "")
g = nk.graph.Square(L, max_neighbor_order=2, pbc=True) if J2 != 0 else nk.graph.Square(L, pbc=True)
hi = nk.hilbert.Spin(s=0.5, N=N, total_sz=0)
H = nk.operator.Heisenberg(hi, g, J=[1.0, J2] if J2 != 0 else 1.0, sign_rule=[True, False] if J2 != 0 else True)

def make_state(model, n_samples, variables=None, sd=seed):
    if FULL:
        return nk.vqs.FullSumState(hi, model, variables=variables, seed=sd)
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    sa = nk.sampler.MetropolisExchange(hi, clusters=pairs, n_chains=16)
    return nk.vqs.MCState(sa, model, n_samples=n_samples, n_discard_per_chain=50, variables=variables, seed=sd,
                          sampler_seed=sd + 1)

# ---------------------------------------------------------------- 1. ground state
sym = nk.models.RBMSymm(symmetries=g.translation_group(), alpha=alpha, param_dtype=complex,
                        use_hidden_bias=False, use_visible_bias=False,
                        kernel_init=jax.nn.initializers.normal(0.02 * min(1.0, 64 / N)))
gs_model = nk.nn.blocks.SymmExpSum(module=sym, symm_group=g.point_group())
vs0 = make_state(gs_model, max(ns, 2000))
import optax, flax.serialization as fser
gs_cache = os.environ.get("GS_CACHE", "")           # trained ground-state parameters, shared by all EVO_SEED repeats
t0 = time.time()
if gs_cache and os.path.isfile(gs_cache):
    with open(gs_cache, "rb") as f_: vs0.variables = fser.from_bytes(vs0.variables, f_.read())
    print(f"GS loaded from {gs_cache}", flush=True)
else:
    sched = optax.piecewise_constant_schedule(0.01, {int(0.3 * gs_iters): 0.4, int(0.7 * gs_iters): 0.375})
    drv = nk.driver.VMC_SR(H, nk.optimizer.Sgd(learning_rate=sched), diag_shift=1e-3, variational_state=vs0)
    drv.run(n_iter=gs_iters, out=nk.logging.RuntimeLog(), show_progress=False)
    if gs_cache:
        with open(gs_cache, "wb") as f_: f_.write(fser.to_bytes(vs0.variables))
t_gs = time.time() - t0
E0v = vs0.expect(H); E0 = float(np.real(E0v.mean))

# exact reference (only where the Hilbert space fits)
exact = N <= 20
if exact:
    Hs = H.to_sparse()
    from scipy.sparse.linalg import eigsh
    w, v = eigsh(Hs, k=1, which="SA"); E_ex = w[0]; psi_ex = v[:, 0]
    states = np.asarray(hi.all_states())
    Zc = states[:, c]
    psi0 = np.asarray(vs0.to_array(normalize=True)) if FULL else None
    if psi0 is None:
        psi0 = np.asarray(nk.vqs.FullSumState(hi, gs_model, variables=vs0.variables).to_array(normalize=True))
    fid0 = abs(np.vdot(psi_ex, psi0)) ** 2
    if gs_cache and not os.path.isfile(gs_cache + ".npz"):      # the ground-state vector, for PP-NQS on the SAME state
        np.savez(gs_cache + ".npz", psi0=psi0, states=states, pos=np.asarray(g.positions), sign_rule=np.array([True]))
else:
    E_ex = np.nan; fid0 = np.nan
print(f"GS: E/N = {E0 / N:.6f} (exact {E_ex / N:.6f}), fidelity {fid0:.5f}, {t_gs:.1f} s", flush=True)

# ---------------------------------------------------------------- 2. evolution ansatz
class Evo(nn.Module):
    gs: nn.Module                                   # the ground-state module itself, so its parameter tree matches psi0's
    @nn.compact
    def __call__(self, x):
        lp = self.gs(x)
        a = self.param("a", nn.initializers.zeros, (N,), complex)
        ex = nk.models.RBM(alpha=alpha_x, param_dtype=complex, use_visible_bias=False,
                           kernel_init=jax.nn.initializers.normal(1e-3), hidden_bias_init=jax.nn.initializers.normal(1e-3),
                           name="extra")(x)
        return lp + x @ a + ex

evo = Evo(gs=gs_model)
es = evo_seed if evo_seed is not None else seed
var = evo.init(jax.random.PRNGKey(es + 7), jnp.ones((1, N)))
params = dict(var["params"])
assert set(params["gs"].keys()) == set(vs0.variables["params"].keys())
params["gs"] = vs0.variables["params"]
params["a"] = jnp.zeros(N, dtype=complex).at[c].set(1j * np.pi / 2)        # e^{i pi/2 x_c} = i x_c
vs = make_state(evo, max(ns, 1), variables={"params": params}, sd=es + 11)

# phase/norm tracking helpers
def logpsi(p, x):
    return evo.apply({"params": p}, x)
flat = lambda p: jnp.concatenate([jnp.ravel(l) for l in jax.tree_util.tree_leaves(p)])
def mean_O(p):
    """<O_p> = E_{|psi|^2}[d log psi / d p] (holomorphic)."""
    if FULL:
        x = jnp.asarray(hi.all_states()); lp = logpsi(p, x)
        wts = jnp.exp(2 * jnp.real(lp - jnp.max(jnp.real(lp)))); wts = wts / wts.sum()
    else:
        x = vs.samples.reshape(-1, N); wts = jnp.ones(x.shape[0]) / x.shape[0]
    jac = jax.vmap(lambda xx: flat(jax.grad(lambda q: logpsi(q, xx[None])[0], holomorphic=True)(p)))(x)
    return wts @ jac

DRIVER = os.environ.get("DRIVER", "tdvp").lower()     # tdvp: QGT + diag shift + pinv_smooth; schmitt: SNR-regularised
if DRIVER == "schmitt":                                  # TDVP of Schmitt & Heyl, PRL 125, 100503 (2020) (NetKet TDVPSchmitt)
    td = nkx.driver.TDVPSchmitt(H, variational_state=vs, ode_solver=nkx.dynamics.RK4(dt=dt), propagation_type="real",
                                holomorphic=True, diag_shift=dshift, rcond=1e-14, rcond_smooth=float(os.environ.get("RCOND_SMOOTH", "1e-8")),
                                snr_atol=float(os.environ.get("SNR_ATOL", "1")))
else:
    qgt = nk.optimizer.qgt.QGTJacobianDense(holomorphic=True, diag_shift=dshift)
    td = nkx.driver.TDVP(H, variational_state=vs, ode_solver=nkx.dynamics.RK4(dt=dt), qgt=qgt, propagation_type="real")
print(f"driver: {DRIVER}, RK4 dt = {dt}, diag shift {dshift}, {vs.n_parameters} parameters, "
      f"{'exact sums' if FULL else f'{ns} samples'}", flush=True)

import csv as _csv
with open(tag + "_geometry.csv", "w") as f:
    w_ = _csv.writer(f); w_.writerow(["site", "x", "y"])
    for i_, r_ in enumerate(np.asarray(g.positions)): w_.writerow([i_ + 1, r_[0], r_[1]])
out_times = np.round(np.arange(0, tmax + 1e-9, 0.05), 6)
state = {"c": 0.0 + 0.0j, "p_prev": flat(vs.parameters), "O_prev": mean_O(vs.parameters), "E_prev": None, "t_prev": 0.0}
rows = []; mcrows = []; steps = []; wall0 = time.time()

def record(t):
    p = vs.parameters
    if exact:
        psi_t = np.asarray(nk.vqs.FullSumState(hi, evo, variables={"params": p}).to_array(normalize=False)) if not FULL \
            else np.asarray(vs.to_array(normalize=False))
        nrm = np.linalg.norm(psi_t)
        # true state = e^{c} psi_theta / ||psi_theta(0)||-normalised start; C_j = e^{iE0 t} <Z_j psi0| psi(t)> / i
        amp = np.exp(state["c"]) * psi_t / state["n0"]
        ref = expm_multiply(-1j * t * Hs, Zc * psi_ex)                  # exact e^{-iHt} Z_c psi_ex
        for j in range(N):
            Cj = np.exp(1j * E0 * t) * np.vdot(states[:, j] * psi0, amp) / 1j
            Ce = np.exp(1j * E_ex * t) * np.vdot(states[:, j] * psi_ex, ref)
            rows.append((t, j + 1, Cj.real, Cj.imag, Ce.real, Ce.imag))
        fid = abs(np.vdot(ref, psi_t)) ** 2 / nrm ** 2
    else:
        fid = np.nan
    if not FULL:
        # Monte Carlo overlap estimator (any size): with d = conj(log psi0 - log psi_theta) on samples of |psi_theta|^2,
        # <Z_j psi0|psi_theta> / (||psi0|| ||psi_theta||) = E[x_j e^d] / sqrt(E[|e^d|^2]); the phase of the true state is
        # e^{i Im c}, and g0 (the same overlap at t = 0, = i up to the start error) fixes C_c(0) = 1.
        vs.reset(); x = jnp.asarray(vs.samples).reshape(-1, N)
        d = jnp.conj(gs_model.apply(vs0.variables, x) - logpsi(p, x)); m = jnp.max(jnp.real(d))
        e = jnp.exp(d - m); ov = np.asarray((x * e[:, None]).mean(0) / jnp.sqrt(jnp.mean(jnp.abs(e) ** 2)))
        if "g0" not in state: state["g0"] = ov[c]
        Cs = np.exp(1j * E0 * t) * np.exp(1j * np.imag(state["c"])) * ov / state["g0"]
        if not exact:
            for j in range(N):
                rows.append((t, j + 1, Cs[j].real, Cs[j].imag, np.nan, np.nan))
        else:                                               # small clusters: keep the MC estimate next to the exact sums
            mcrows.extend((t, j + 1, Cs[j].real, Cs[j].imag) for j in range(N))
    steps.append((t, float(np.real(vs.expect(H).mean)) / N, fid, time.time() - wall0))
    print(f"t = {t:.3f}  E/N {steps[-1][1]:.5f}  fidelity vs exact {fid:.5f}  wall {steps[-1][3]:.1f} s", flush=True)

if exact:
    psi_init = np.asarray(vs.to_array(normalize=False)) if FULL else \
        np.asarray(nk.vqs.FullSumState(hi, evo, variables={"params": vs.parameters}).to_array(normalize=False))
    # fix the start: psi_theta(0) = n0 * i Z_c psi0 up to a global constant (extra RBM ~ const)
    state["n0"] = np.vdot(1j * Zc * psi0, psi_init)
record(0.0)

def cb(step, logdata, driver):
    t = float(driver.t)
    E = complex(vs.expect(H).mean)
    p_now = flat(vs.parameters); O_now = mean_O(vs.parameters)
    dtau = t - state["t_prev"]
    if dtau > 0:
        Ebar = E if state["E_prev"] is None else 0.5 * (E + state["E_prev"])
        dO = 0.5 * (O_now + state["O_prev"])
        state["c"] += -1j * Ebar * dtau - complex(jnp.dot(dO, p_now - state["p_prev"]))
    state.update(p_prev=p_now, O_prev=O_now, E_prev=E, t_prev=t)
    if any(abs(t - to) < 1e-8 for to in out_times[1:]):
        record(t)
    return True

t1 = time.time()
td.run(T=tmax, callback=cb, tstops=list(out_times[1:]), show_progress=False, out=nk.logging.RuntimeLog())
t_evo = time.time() - t1
nsteps = int(round(tmax / dt))
import csv
with open(tag + "_corr.csv", "w") as f:
    w = csv.writer(f); w.writerow(["t", "site", "re", "im", "exact_re", "exact_im"]); w.writerows(rows)
if mcrows:
    with open(tag + "_mccorr.csv", "w") as f:
        w = csv.writer(f); w.writerow(["t", "site", "re", "im"]); w.writerows(mcrows)
with open(tag + "_steps.csv", "w") as f:
    w = csv.writer(f); w.writerow(["t", "E_per_site", "fidelity_vs_exact", "wall_s"]); w.writerows(steps)
P = vs.n_parameters
print(f"RESULT,{DRIVER},{L},{J2},{alpha},{alpha_x},{dt},{tmax},{ns},{dshift},{P},{E0 / N:.6f},{fid0:.5f},{t_gs:.1f},{t_evo:.1f},"
      f"{t_evo / nsteps:.4f}", flush=True)
