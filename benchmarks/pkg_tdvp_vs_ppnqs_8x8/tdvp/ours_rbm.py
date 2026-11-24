"""ours_rbm.py -- the PP-NQS ground state (PauliNQS complex RBM, translation-shared filters, zero biases, Marshall sign) as a
NetKet/flax module, so that TDVP-NQS starts from exactly the state PP-NQS contracts.

    log psi(sigma) = sum_h log cosh( sum_q W_hq sigma_q ) + i pi [#(sigma_q = +1, q in A) odd],   W_hq = w[idx_hq]

The trainable parameters are the 8 x N shared filter weights w (512 complex numbers for 8x8, alpha = 8), as in PauliNQS; idx ties
the M = alpha N hidden units to them (found from the exported dense W and verified to reproduce it exactly).  The Marshall sign is
fixed (not trained), so the Hamiltonian must be the plain Heisenberg one (NetKet sign_rule = False).
load_ours(path, positions) -> (module, params, info); export file from ours/export_rbm.jl.
"""
import numpy as np, jax, jax.numpy as jnp, flax.linen as nn
from netket.utils import HashableArray

def snake_xy(q, L):                       # PauliNQS square lattice: site q (0-based) in snake order (pp_nqs_lib.jl snake_coord_pp)
    row, pos = divmod(q, L); return (pos if row % 2 == 0 else L - 1 - pos), row

def _read(path):
    W, S, lp = [], [], []
    for line in open(path):
        tag, *v = line.split()
        if tag == "N": N, M, L = int(v[0]), int(v[2]), int(v[4])
        elif tag == "A": A = np.array(v, int).astype(bool)
        elif tag == "W": x = np.array(v, float); W.append(x[0::2] + 1j * x[1::2])
        elif tag == "S": S.append(np.array(v[:-2], int)); lp.append(float(v[-2]) + 1j * float(v[-1]))
        elif tag in ("a", "b"):
            x = np.array(v, float); assert np.allclose(x, 0), f"non-zero {tag}: the port assumes zero biases"
    return N, M, L, A, np.array(W), np.array(S), np.array(lp)

def _tie(W, L):
    """Find base filters w (F x N) and idx (M x N) with W = w.flat[idx]: each hidden row is a translation of a base row."""
    M, N = W.shape; xy = np.array([snake_xy(q, L) for q in range(N)]); qof = {tuple(c): q for q, c in enumerate(xy)}
    trans = [np.array([qof[((x - tx) % L, (y - ty) % L)] for x, y in xy]) for ty in range(L) for tx in range(L)]
    bases, idx = [], np.zeros((M, N), np.int32)
    for h in range(M):
        for f, w in enumerate(bases):
            hit = next((T for T in trans if np.allclose(W[h], w[T], atol=1e-12)), None)
            if hit is not None: idx[h] = f * N + hit; break
        else:
            bases.append(W[h].copy()); idx[h] = (len(bases) - 1) * N + np.arange(N)
    w = np.array(bases); err = np.max(np.abs(w.reshape(-1)[idx] - W))
    return w, idx, err

class OursRBM(nn.Module):
    idx: HashableArray       # M x N into the flattened filters
    perm: HashableArray      # NetKet site i -> our site q
    A: HashableArray         # Marshall sublattice flags (our site order)
    w0: HashableArray        # initial filters (F x N, complex)
    @nn.compact
    def __call__(self, x):
        w = self.param("w", lambda key: jnp.asarray(np.asarray(self.w0), jnp.complex128))
        s = jnp.zeros_like(x).at[..., jnp.asarray(np.asarray(self.perm))].set(x)          # sigma in our site order
        th = s @ w.reshape(-1)[jnp.asarray(np.asarray(self.idx))].T
        lc = jnp.sum(jnp.log(jnp.cosh(th)), axis=-1)
        nA = jnp.sum((s > 0) & jnp.asarray(np.asarray(self.A)), axis=-1)
        return lc + 1j * jnp.pi * (nA % 2)

def load_ours(path, positions, check=True):
    N, M, L, A, W, S, lp = _read(path)
    w0, idx, err = _tie(W, L)
    pos = np.round(np.asarray(positions)).astype(int); qof = {snake_xy(q, L): q for q in range(N)}
    perm = np.array([qof[(x % L, y % L)] for x, y in pos])
    mod = OursRBM(idx=HashableArray(idx), perm=HashableArray(perm), A=HashableArray(A), w0=HashableArray(w0)); params = mod.init(jax.random.PRNGKey(0), jnp.ones((1, N)))["params"]
    info = dict(N=N, M=M, L=L, n_filters=w0.shape[0], tie_err=float(err))
    if check:                                   # reference configurations are in OUR site order: x_NK[i] = sigma[perm[i]]
        x = jnp.asarray(S[:, perm], jnp.float64); got = np.asarray(mod.apply({"params": params}, x))
        d = got - lp; d -= d[0]; d = d.real + 1j * ((d.imag + np.pi) % (2 * np.pi) - np.pi)
        info["max_logpsi_dev"] = float(np.max(np.abs(d)))
    return mod, params, info
