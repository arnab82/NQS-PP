#!/usr/bin/env python3
"""exact4_window.py -- window sensitivity without truncation or sampling: exact dynamics of the exact ground state on the
4x4 J1-J2 cluster (J2 = 0, 0.2, 0.5), C^zz(k,t) on t = 0, 0.05, ..., 0.50 (code time, Pauli Hamiltonian
H = sum_b J_b (XX+YY+ZZ)).  Writes one signals file per J2 in the format of psd_ranks_damp.jl (L,kx,ky,real,t,Re,Im),
which is then fitted by PSD-Prony at several windows (window_exact4.sh).

C_cj(t) = <psi0| s_c(t) s_j |psi0> = < e^{+i(H-E0)t} s_c psi0 | s_j psi0 >,   C(k,t) = sum_j e^{ik.(r_j - r_c)} C_cj(t).
    python3 exact4_window.py  -> exact4/win_j1j2_{00,02,05}_exact_signals.csv
"""
import os, itertools, numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, expm_multiply

H_ = os.path.dirname(os.path.abspath(__file__)); L = 4; N = L * L
TS = np.round(np.arange(0, 0.5 + 1e-9, 0.05), 3)
site = lambda x, y: (x % L) + L * (y % L)
NN = sorted({tuple(sorted((site(x, y), site(x + dx, y + dy)))) for x in range(L) for y in range(L) for dx, dy in ((1, 0), (0, 1))})
NNN = sorted({tuple(sorted((site(x, y), site(x + dx, y + dy)))) for x in range(L) for y in range(L) for dx, dy in ((1, 1), (1, -1))})
basis = np.array([sum(1 << i for i in c) for c in itertools.combinations(range(N), N // 2)], dtype=np.int64)
index = {s: k for k, s in enumerate(basis)}

def hamiltonian(J2):
    rows, cols, vals = [], [], []
    diag = np.zeros(len(basis))
    for bonds, J in ((NN, 1.0), (NNN, J2)):
        if J == 0: continue
        for i, j in bonds:
            si = (basis >> i) & 1; sj = (basis >> j) & 1
            par = si == sj
            diag += J * np.where(par, 1.0, -1.0)                  # ZZ
            for k in np.nonzero(~par)[0]:                          # XX + YY = 2 (exchange) on an antiparallel pair
                rows.append(index[int(basis[k] ^ ((1 << i) | (1 << j)))]); cols.append(k); vals.append(2.0 * J)
    n = len(basis)
    return csr_matrix((vals, (rows, cols)), shape=(n, n)) + csr_matrix((diag, (np.arange(n), np.arange(n))), shape=(n, n))

for J2 in (0.0, 0.2, 0.5):
    Hm = hamiltonian(J2)
    w, v = eigsh(Hm, k=2, which="SA"); E0 = w[0]; psi = v[:, 0]
    print(f"J2 = {J2}: E0/N = {E0 / N:.6f} (Pauli), gap to next {w[1] - w[0]:.4f}", flush=True)
    Z = np.array([np.where((basis >> j) & 1, 1.0, -1.0) for j in range(N)])   # sigma^z_j diagonal
    c = 0; src = Z[c] * psi; tgt = Z * psi[None, :]                           # s_c psi0, s_j psi0
    wt = expm_multiply(1j * Hm, src.astype(complex), start=0.0, stop=TS[-1], num=len(TS), endpoint=True)   # e^{+iHt} s_c psi0
    # w(t) = e^{-iE0 t} wt;  C_cj = <w|s_j psi0> = sum conj(w) s_j psi0 = e^{+iE0 t} tgt @ conj(wt)
    C = np.array([np.exp(1j * E0 * t) * (tgt @ np.conj(wt[k])) for k, t in enumerate(TS)])   # C_cj(t), shape (T, N)
    xy = np.array([(j % L, j // L) for j in range(N)])
    with open(os.path.join(H_, "exact4", f"win_j1j2_{int(round(10 * J2)):02d}_exact_sites.csv"), "w") as f:   # per site, by displacement
        f.write("t,dx,dy,re,im\n")
        for k, t in enumerate(TS):
            for j in range(N):
                f.write(f"{t:.2f},{(xy[j, 0] - xy[c, 0]) % L},{(xy[j, 1] - xy[c, 1]) % L},{C[k, j].real:.10e},{C[k, j].imag:.10e}\n")
    out = os.path.join(H_, "exact4", f"win_j1j2_{int(round(10 * J2)):02d}_exact_signals.csv")
    with open(out, "w") as f:
        f.write("L,kx,ky,real,t,Re,Im\n")
        for nx in range(L):
            for ny in range(L):
                kx, ky = 2 * np.pi * nx / L, 2 * np.pi * ny / L
                ph = np.exp(1j * (kx * (xy[:, 0] - xy[c, 0]) + ky * (xy[:, 1] - xy[c, 1])))
                for k, t in enumerate(TS):
                    s = ph @ C[k]
                    f.write(f"{L},{kx:.6f},{ky:.6f},0,{t:.2f},{s.real:.10e},{s.imag:.10e}\n")
    print("wrote", out, flush=True)
