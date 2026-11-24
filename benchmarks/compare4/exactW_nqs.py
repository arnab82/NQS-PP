#!/usr/bin/env python3
"""exactW_nqs.py -- the PP-NQS estimator in its tightest limit on 4x4: the EXACT Heisenberg operator W(t) = e^{iHt} Z_c e^{-iHt}
(epsilon -> 0, no weight cap, no Trotter step, retained norm 1), contracted with a variational state |psi>:

    C_j(t) = <psi| W(t) Z_j |psi> / <psi|psi> = E_{sigma ~ |psi|^2} [ (W(t) Z_j psi)(sigma) / psi(sigma) ]

in two modes, like TDVP-NQS: exact sums (no sampling: the state error only) and 4 independent tasks x 2000 fresh samples per time
(exact sampling from |psi|^2).  States: the exact ground state (check), our PP-NQS state (Julia dump_projected.jl), and the
TDVP-NQS ground state (tdvp_corr.py GS_CACHE.npz), so that PP-NQS and TDVP-NQS can be compared on the SAME state.
Pauli Hamiltonian H = sum_b J_b (XX+YY+ZZ), code time, zz channel, source at the origin; t = 0 ... 0.50 in steps of 0.05.
    python3 exactW_nqs.py J2 -> exactW/exactW_J2{00,05}.csv (state,mode,t,dx,dy,Re,Im,err) + state checks on stdout
"""
import os, sys, itertools, numpy as np, pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, expm_multiply

H_ = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H_); L = 4; N = L * L; c = 0
J2 = float(sys.argv[1]); tagJ = f"{int(round(10 * J2)):02d}"
TS = np.round(np.arange(0, 0.5 + 1e-9, 0.05), 2); NS = 2000; NTASK = 4
site = lambda x, y: (x % L) + L * (y % L)
NN = sorted({tuple(sorted((site(x, y), site(x + dx, y + dy)))) for x in range(L) for y in range(L) for dx, dy in ((1, 0), (0, 1))})
NNN = sorted({tuple(sorted((site(x, y), site(x + dx, y + dy)))) for x in range(L) for y in range(L) for dx, dy in ((1, 1), (1, -1))})
basis = np.array([sum(1 << i for i in cc) for cc in itertools.combinations(range(N), N // 2)], dtype=np.int64)
index = {int(s): k for k, s in enumerate(basis)}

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

Hm = hamiltonian(J2); w, v = eigsh(Hm, k=1, which="SA"); psi_ex = v[:, 0].astype(complex)
Z = np.array([np.where((basis >> j) & 1, 1.0, -1.0) for j in range(N)]); xy = np.array([(j % L, j // L) for j in range(N)])
sublA = np.array([(x + y) % 2 == 0 for x, y in xy])
marshall = (-1.0) ** np.array([sum(((s >> j) & 1) for j in range(N) if sublA[j]) for s in basis])

def from_julia(f):                       # dump_projected.jl: "i Re Im", bit j-1 = site j (x + L y); global flip is harmless here
    d = np.loadtxt(f); psi = np.zeros(len(basis), complex)
    for i, re, im in d:
        k = index.get(int(i))
        if k is not None: psi[k] = re + 1j * im
    return psi

def from_netket(f):                      # tdvp_corr.py: psi0 over hi.all_states() (+-1), NetKet site positions; Marshall-rotated basis
    z = np.load(f); pos = np.round(z["pos"]).astype(int); bit = (pos[:, 0] % L) + L * (pos[:, 1] % L)
    psi = np.zeros(len(basis), complex)
    for row, a in zip(z["states"], z["psi0"]):
        s = int(sum(1 << int(bit[i]) for i in range(N) if row[i] > 0)); psi[index[s]] = a
    best = max((psi, psi * marshall), key=lambda p: abs(np.vdot(psi_ex, p / np.linalg.norm(p))))   # undo the sign rule if needed
    return best

states = {"exact": psi_ex}
f_ours = os.path.join(H_, "exactW", f"psi_ours_{'j1j2_05' if J2 > 0 else 'square_00'}.txt")
if os.path.isfile(f_ours): states["ours"] = from_julia(f_ours)
f_td = os.path.join(B, "tdvp", f"gs_L4_J2{J2}_a4_ns2000_s1.msgpack.npz")
if os.path.isfile(f_td): states["tdvp_gs"] = from_netket(f_td)
for k_, p in states.items():
    p /= np.linalg.norm(p); E = np.real(np.vdot(p, Hm @ p))
    print(f"J2={J2} state {k_:8s}: E/N = {E / N / 4:.6f} (S.S), dE {100 * (E - w[0]) / abs(w[0]):+.4f} %, fidelity {abs(np.vdot(psi_ex, p)) ** 2:.6f}", flush=True)

rows = []; rng = np.random.default_rng(12345)
for name, psi in states.items():
    # A_j(t) = e^{iHt} Z_c e^{-iHt} Z_j psi  for every j and t
    A = np.zeros((len(TS), N, len(basis)), complex)
    for j in range(N):
        phi = expm_multiply(-1j * Hm, Z[j] * psi, start=0.0, stop=TS[-1], num=len(TS), endpoint=True)
        for k, t in enumerate(TS):
            A[k, j] = expm_multiply(1j * t * Hm, Z[c] * phi[k]) if t > 0 else Z[c] * phi[k]
    p = np.abs(psi) ** 2; p /= p.sum()
    for k, t in enumerate(TS):
        Cex = A[k] @ np.conj(psi)                                       # exact sums
        for j in range(N):
            rows.append((name, "exact_sums", t, *((xy[j] - xy[c]) % L), Cex[j].real, Cex[j].imag, 0.0))
        if name == "exact": continue
        for task in range(1, NTASK + 1):                                 # fresh samples per task and time, like PP-NQS
            s = rng.choice(len(basis), size=NS, p=p); K = A[k][:, s] / psi[s][None, :]
            m = K.mean(1); e = np.sqrt((K.real.var(1, ddof=1) + K.imag.var(1, ddof=1)) / NS)
            for j in range(N):
                rows.append((name, f"task{task}", t, *((xy[j] - xy[c]) % L), m[j].real, m[j].imag, e[j]))
    print(f"  {name}: done", flush=True)
D = pd.DataFrame(rows, columns=["state", "mode", "t", "dx", "dy", "Re", "Im", "err"])
D.to_csv(os.path.join(H_, "exactW", f"exactW_J2{tagJ}.csv"), index=False); print("wrote", f"exactW/exactW_J2{tagJ}.csv")
