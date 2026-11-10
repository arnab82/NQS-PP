"""4×4 J1–J2: RBM projected over the 32-element lattice group (2×2-cell translations × 8 point operations about the centre
of plaquette 0), in the SYMMETRIC plaquette frame (sym_frame.py; elements with F also flip all spins, and act with
per-plaquette signs) or in the original frame with the Marshall rotation (same group without flips/signs), NetKet VMC_SR.
    ψ_P(σ) = Σ_g s_g(g⁻¹σ) ψ_RBM(g⁻¹σ)
usage: python train_nk_sym.py J2 ITERS NS SEED ALPHA sym|orig   -> RESULT line (exact energy, ΔE, fidelity)"""
import sys, time, itertools, numpy as np, jax, jax.numpy as jnp, optax, netket as nk, flax.linen as fnn
import scipy.sparse.linalg as sla
J2, iters, ns, seed = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
alpha = int(sys.argv[5]); frame = sys.argv[6]
L = 4; N = 16; corner = [(0, 0), (1, 0), (0, 1), (1, 1)]
P = [(a, b) for b in range(0, L, 2) for a in range(0, L, 2)]
site = {(a + dx, b + dy): 4 * p + c for p, (a, b) in enumerate(P) for c, (dx, dy) in enumerate(corner)}
xy = {v: k for k, v in site.items()}
names = ["E", "C2", "md", "md2", "C4F", "C43F", "mxF", "myF"]
geo = {"E": lambda x, y: (x, y), "C2": lambda x, y: (1 - x, 1 - y), "md": lambda x, y: (y, x), "md2": lambda x, y: (1 - y, 1 - x),
       "C4F": lambda x, y: (1 - y, x), "C43F": lambda x, y: (y, 1 - x), "mxF": lambda x, y: (1 - x, y), "myF": lambda x, y: (x, 1 - y)}
if frame == "sym":
    up = np.load("u_sym.npy"); Rp = np.load("usym_rho.npy"); flips = {g: g.endswith("F") for g in names}
else:
    marsh = np.array([(-1) ** (((c >> 2) & 1 == 0) + ((c >> 1) & 1 == 0)) for c in range(16)], float)
    up = np.diag(marsh); Rp = None; flips = {g: False for g in names}
perms, flipf, dtab = [], [], []
for (tx, ty) in ((0, 0), (2, 0), (0, 2), (2, 2)):
    for gi, g in enumerate(names):
        pi = np.zeros(N, int)
        for i in range(N):
            x, y = xy[i]; gx, gy = geo[g](x, y); pi[i] = site[((gx + tx) % L, (gy + ty) % L)]
        perms.append(pi); flipf.append(flips[g])
        if Rp is not None:
            gc = [int(np.argmax(np.abs(Rp[gi][:, c]))) for c in range(16)]; dtab.append([Rp[gi][gc[c], c] for c in range(16)])
        else: dtab.append([1.0] * 16)
perms = np.array(perms); flipf = np.array(flipf); dtab = np.array(dtab); G = len(perms)
bonds = {}
for (x, y), i in site.items():
    for (dx, dy), J in (((1, 0), 1.0), ((0, 1), 1.0), ((1, 1), J2), ((1, -1), J2)):
        bonds[tuple(sorted((i, site[((x + dx) % L, (y + dy) % L)])))] = J
SS = np.array([[.25, 0, 0, 0], [0, -.25, .5, 0], [0, .5, -.25, 0], [0, 0, 0, .25]])
def embed(ns_, i, j, m):
    out = np.zeros((2 ** ns_, 2 ** ns_))
    for a, b in itertools.product(range(2 ** ns_), repeat=2):
        ba = [(a >> (ns_ - 1 - k)) & 1 for k in range(ns_)]; bb = [(b >> (ns_ - 1 - k)) & 1 for k in range(ns_)]
        if all(ba[k] == bb[k] for k in range(ns_) if k not in (i, j)): out[a, b] = m[2 * ba[i] + ba[j], 2 * bb[i] + bb[j]]
    return out
blocks = {}
for (i, j), J in bonds.items():
    p, q = sorted((i // 4, j // 4))
    if p == q: key = (p,); m = J * embed(4, i % 4, j % 4, SS)
    else:
        key = (p, q); ii = (i % 4) if i // 4 == p else 4 + i % 4; jj = (j % 4) if j // 4 == p else 4 + j % 4
        m = J * embed(8, *sorted((ii, jj)), SS)
    blocks[key] = blocks.get(key, 0) + m
hi = nk.hilbert.Spin(s=0.5, N=N, total_sz=0)
ops, acts = [], []
for key, m in blocks.items():
    Uk = up if len(key) == 1 else np.kron(up, up); ops.append(Uk.T @ m @ Uk); acts.append([4 * p + c for p in key for c in range(4)])
H = nk.operator.LocalOperator(hi, ops, acts)
ls = np.array(hi.local_states)
PERMS = jnp.array(perms); FLIP = jnp.array(flipf); LOGD = jnp.log(jnp.array(dtab, dtype=complex))
class ProjRBM(fnn.Module):
    alpha: int
    @fnn.compact
    def __call__(self, x):
        rbm = nk.models.RBM(alpha=self.alpha, param_dtype=complex, kernel_init=jax.nn.initializers.normal(0.01))
        def term(pi, fl, logd):
            xg = jnp.where(fl, -x[..., pi], x[..., pi]); bits = (xg == ls[1]).astype(jnp.int32)
            loc = sum(bits[..., 4 * jnp.arange(4) + k] * (8 >> k) for k in range(4))
            return rbm(xg) + jnp.sum(logd[loc], axis=-1)
        return jax.scipy.special.logsumexp(jnp.stack([term(PERMS[g], FLIP[g], LOGD[g]) for g in range(G)], -1), axis=-1)
sampler = nk.sampler.MetropolisExchange(hi, clusters=[(i, j) for i in range(N) for j in range(i + 1, N)], n_chains=16)
vs = nk.vqs.MCState(sampler, ProjRBM(alpha=alpha), n_samples=ns, n_discard_per_chain=50, seed=seed, sampler_seed=seed + 1)
sched = optax.piecewise_constant_schedule(0.01, {int(0.4 * iters): 0.5, int(0.75 * iters): 0.4})
drv = nk.driver.VMC_SR(H, nk.optimizer.Sgd(learning_rate=sched), diag_shift=1e-3, variational_state=vs)
Hs = H.to_sparse(); w0, V0 = sla.eigsh(Hs, k=1, which="SA"); Eex = w0[0] / N
log = nk.logging.RuntimeLog(); t0 = time.time(); drv.run(n_iter=iters, out=log, show_progress=False)
Es = np.real(log.data["Energy"]["Mean"]) / N
v = np.asarray(vs.to_array()); Ev = np.real(v.conj() @ (Hs @ v)) / N; fid = abs(V0[:, 0].conj() @ v) ** 2
np.save(f"nksym_{frame}_J2_{J2}_a{alpha}_psi.npy", v)
print(f"RESULT,frame={frame},J2={J2},alpha={alpha},{Eex:.6f},{Ev:.6f},{(Ev - Eex) / abs(Eex) * 100:.3f}%,fid {fid:.4f},"
      f"E(it {iters // 5},{2 * iters // 5}) {Es[iters // 5 - 1]:.4f} {Es[2 * iters // 5 - 1]:.4f},{time.time() - t0:.0f}s", flush=True)
