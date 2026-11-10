#!/usr/bin/env python3
"""netket_run.py -- the NetKet side of the NetKet vs NQS-PP comparison (benchmarks/netket/README.md).

Same ansatz as code/train_projected.jl: translation-symmetric complex RBM (log cosh, alpha filters, no biases),
projected onto the trivial irrep of the point group, psi_P(s) = sum_g psi_RBM(g s); Marshall sign on the J1 bonds
(NetKet: sign_rule on the Hamiltonian; ours: sign prior in the amplitude, equivalent). S^z = 0 sector, Metropolis
exchange moves between any two sites, SR (VMC_SR), learning rate 0.01 -> 0.004 (30 %) -> 0.0015 (70 %), diag shift 1e-3.

    python netket_run.py L J2 alpha iters nsamples [seed]      -> prints one RESULT line (CSV)
Energies per site in Pauli units (NetKet's Heisenberg uses Pauli matrices; 4 x the S.S energy).
"""
import sys, time, json
import numpy as np
import jax, jax.numpy as jnp, optax
import netket as nk

L, J2, alpha, iters, ns = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
seed = int(sys.argv[6]) if len(sys.argv) > 6 else 1
N = L * L
g = nk.graph.Square(L, max_neighbor_order=2, pbc=True) if J2 != 0 else nk.graph.Square(L, pbc=True)
hi = nk.hilbert.Spin(s=0.5, N=N, total_sz=0)
J = [1.0, J2] if J2 != 0 else 1.0
H = nk.operator.Heisenberg(hi, g, J=J, sign_rule=[True, False] if J2 != 0 else True)
rbm = nk.models.RBMSymm(symmetries=g.translation_group(), alpha=alpha, param_dtype=complex,
                        use_hidden_bias=False, use_visible_bias=False,
                        kernel_init=jax.nn.initializers.normal(0.02 * min(1.0, 64 / N)))
model = nk.nn.blocks.SymmExpSum(module=rbm, symm_group=g.point_group())
pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
sampler = nk.sampler.MetropolisExchange(hi, clusters=pairs, n_chains=16)
vs = nk.vqs.MCState(sampler, model, n_samples=ns, n_discard_per_chain=50, seed=seed, sampler_seed=seed + 1)
sched = optax.piecewise_constant_schedule(0.01, {int(0.3 * iters): 0.4, int(0.7 * iters): 0.375})
opt = nk.optimizer.Sgd(learning_rate=sched)
drv = nk.driver.VMC_SR(H, opt, diag_shift=1e-3, variational_state=vs)
log = nk.logging.RuntimeLog()
t0 = time.time(); drv.run(n_iter=iters, out=log, show_progress=False); t_train = time.time() - t0
vs.n_samples = 20000
E = vs.expect(H)
nparams = vs.n_parameters
print(f"RESULT,netket,{L},{J2},{alpha},{iters},{ns},{nparams},{E.mean.real / N:.6f},{E.error_of_mean / N:.6f},"
      f"{E.variance / N:.5f},{t_train:.1f},{t_train / iters:.3f}")
