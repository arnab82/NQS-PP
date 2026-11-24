#!/usr/bin/env python3
"""exact4_lines.py -- exact spectral lines of S^zz(k,w) on the 4x4 J1-J2 cluster (J2 = 0, 0.2, 0.3, 0.5): Lanczos from
sigma^z_k|psi0> (150 steps, full reorthogonalisation) gives Ritz energies w_n = E_n - E0 and weights |<n|s_k psi0>|^2 / N
(the poles of C(k,t) = sum_n w_n e^{-i w_n t}).  Lowest line = lowest pole with w > 0.05 J carrying >= 20 % of S(k)
(the paper's selection rule), in J (Pauli / 4).  Same Hamiltonian and conventions as exact4_window.py.
    python3 exact4_lines.py -> exact4/win_exact_lines.csv (J2,kx,ky,S,omega_low,weight_frac)
"""
import os, itertools, numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

H_ = os.path.dirname(os.path.abspath(__file__)); L = 4; N = L * L
site = lambda x, y: (x % L) + L * (y % L)
NN = sorted({tuple(sorted((site(x, y), site(x + dx, y + dy)))) for x in range(L) for y in range(L) for dx, dy in ((1, 0), (0, 1))})
NNN = sorted({tuple(sorted((site(x, y), site(x + dx, y + dy)))) for x in range(L) for y in range(L) for dx, dy in ((1, 1), (1, -1))})
basis = np.array([sum(1 << i for i in c) for c in itertools.combinations(range(N), N // 2)], dtype=np.int64)
index = {s: k for k, s in enumerate(basis)}

def hamiltonian(J2):
    rows, cols, vals = [], [], []; diag = np.zeros(len(basis))
    for bonds, J in ((NN, 1.0), (NNN, J2)):
        if J == 0: continue
        for i, j in bonds:
            par = ((basis >> i) & 1) == ((basis >> j) & 1); diag += J * np.where(par, 1.0, -1.0)
            for k in np.nonzero(~par)[0]:
                rows.append(index[int(basis[k] ^ ((1 << i) | (1 << j)))]); cols.append(k); vals.append(2.0 * J)
    n = len(basis)
    return csr_matrix((vals, (rows, cols)), shape=(n, n)) + csr_matrix((diag, (np.arange(n), np.arange(n))), shape=(n, n))

def lanczos_poles(Hm, v0, m=150):
    nrm = np.linalg.norm(v0); V = np.zeros((m, len(v0)), complex); V[0] = v0 / nrm; a = np.zeros(m); b = np.zeros(m - 1)
    for k in range(m):
        w = Hm @ V[k]; a[k] = np.real(np.vdot(V[k], w)); w -= V[:k + 1].T @ (V[:k + 1].conj() @ w)
        w -= V[:k + 1].T @ (V[:k + 1].conj() @ w)
        if k < m - 1:
            b[k] = np.linalg.norm(w)
            if b[k] < 1e-10: m = k + 1; a = a[:m]; b = b[:m - 1]; break
            V[k + 1] = w / b[k]
    T = np.diag(a) + np.diag(b, 1) + np.diag(b, -1); e, U = np.linalg.eigh(T)
    return e, nrm ** 2 * np.abs(U[0]) ** 2

rows = []
for J2 in (0.0, 0.2, 0.3, 0.5):
    Hm = hamiltonian(J2); w, v = eigsh(Hm, k=1, which="SA"); E0 = w[0]; psi = v[:, 0]
    Z = np.array([np.where((basis >> j) & 1, 1.0, -1.0) for j in range(N)]); xy = np.array([(j % L, j // L) for j in range(N)])
    for nx in range(L):
        for ny in range(nx, L):
            if nx + ny == 0 or ny > L // 2 or nx > L // 2: continue          # irreducible wedge 0 <= nx <= ny <= 2
            kx, ky = 2 * np.pi * nx / L, 2 * np.pi * ny / L
            vk = (np.exp(1j * (kx * xy[:, 0] + ky * xy[:, 1]))[:, None] * Z).sum(0) * psi
            e, wt = lanczos_poles(Hm, vk); om = (e - E0) / 4; wt = wt / N; S = wt.sum()
            keep = (om > 0.05) & (wt >= 0.2 * S); o = np.sort(om[keep])
            rows.append((J2, kx, ky, S, o[0] if len(o) else np.nan, wt[keep][np.argsort(om[keep])][0] / S if len(o) else np.nan))
            print(f"J2={J2} k=({nx},{ny})  S={S:.4f}  lowest line {rows[-1][4]:.4f} J ({rows[-1][5]:.2f} of weight)", flush=True)
import pandas as pd
pd.DataFrame(rows, columns=["J2", "kx", "ky", "S", "omega_low", "weight_frac"]).to_csv(os.path.join(H_, "exact4", "win_exact_lines.csv"), index=False)
