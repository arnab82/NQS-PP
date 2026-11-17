"""superres.py -- super-resolution of short-time correlators C(t), t = 0, dt, ..., used to cross-check PSD-Prony.

    smp(c)                 symmetric matrix pencil on C(-t) = C(t)* (2n-1 points): poles projected on the unit circle,
                           weights by NNLS. No positivity imposed -- agreement with PSD-Prony means the data place the line.
    fdm(c)                 windowed filter diagonalization (tiles in reporting units), spurious eigenvalues dropped
                           (|gamma| > 1, |d| > 2|C(0)|), weights by NNLS on the FDM frequencies.
Set superres.DT (time step) and superres.DIV (4 for Pauli-unit Heisenberg models, 1 if H is in reporting units) first;
frequencies are returned as omega = (angular frequency) / DIV.
"""
import numpy as np
from scipy.optimize import nnls
DT = 0.05; DIV = 4.0
TILES = [(-3, -1), (-1, 0), (0, 1), (1, 2), (2, 3.5), (3.5, 6), (6, 9)]

def sym(c):
    return np.arange(-len(c) + 1, len(c)), np.concatenate([np.conj(c[:0:-1]), c])
def nnls_w(n, cs, z):
    A = z[None, :] ** n[:, None]
    return nnls(np.vstack([A.real, A.imag]), np.concatenate([cs.real, cs.imag]))[0]
def smp(c, rel=0.01, cap=4):
    n, cs = sym(c); Nn = len(cs); Lh = Nn // 2
    Y = np.array([cs[i:i + Lh + 1] for i in range(Nn - Lh)]); _, s, Vh = np.linalg.svd(Y, full_matrices=False)
    M = int(np.clip((s / s[0] > rel).sum(), 1, cap)); V = Vh[:M].T
    z = np.linalg.eigvals(np.linalg.pinv(V[:-1]) @ V[1:]); z = z / np.abs(z)
    return -np.angle(z) / DT / DIV, nnls_w(n, cs, z)
def fdm_window(cs, Nm, lo, hi, K=3, q=1e-4):
    M = (len(cs) - 2) // 2; m = np.arange(M + 1)
    zb = np.exp(-1j * DIV * np.linspace(lo, hi, K) * DT); E = zb[:, None] ** (-m[None, :])
    Hk = lambda p: np.array([[cs[a + b + p] for b in range(M + 1)] for a in range(M + 1)])
    U0 = E @ Hk(0) @ E.T; U1 = E @ Hk(1) @ E.T; cv = E @ cs[:M + 1]; reg = q * np.linalg.norm(U0)
    u, B = np.linalg.eig(np.linalg.solve(U0.conj().T @ U0 + reg ** 2 * np.eye(K), U0.conj().T @ U1))
    d = (B.T @ cv) ** 2 / np.einsum("jk,jl,lk->k", B, U0, B)
    return u, d * u ** Nm
def fdm(c):
    n, cs = sym(c); Nm = -n[0]; c0 = abs(cs[Nm]); Z = []
    for lo, hi in TILES:
        u, a = fdm_window(cs, Nm, lo, hi)
        om = -np.angle(u) / DT / DIV; ga = -np.log(np.abs(u)) / DT / DIV
        k = (om >= lo) & (om < hi) & (np.abs(ga) < 1.0) & (np.abs(a) < 2 * c0); Z += list(u[k])
    z = np.array(Z); z = z / np.abs(z)
    return -np.angle(z) / DT / DIV, nnls_w(n, cs, z)
