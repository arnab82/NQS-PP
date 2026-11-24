#!/usr/bin/env python3
"""trotterW_nqs.py -- PP-NQS on 4x4 with the SAME Trotter step as TDVP-NQS and no truncation at all: the operator is the Strang
product of pp_propagate_save.jl, W(t) = V^{dagger n} Z_c V^n, with V = prod_{Q in order} e^{-i h_Q dt/2 Q} prod_{Q reversed} e^{-i h_Q dt/2 Q}
(the same term order, from pauli_hamiltonian -> exactW/terms_*.txt, and the same half-angle convention as PauliOperators.evolve!),
evaluated exactly on the full 2^16 space (epsilon -> 0, no weight cap, retained norm 1).  It is contracted with a variational
state exactly as PP-NQS does:
    C_j(t) = <psi| W(t) Z_j |psi> / <psi|psi> = E_{sigma ~ |psi|^2} [ (W(t) Z_j psi)(sigma) / psi(sigma) ]
in two modes, like TDVP-NQS: exact sums (no sampling) and 4 independent tasks x 2000 fresh samples per time.
States: the exact ground state (check), the TDVP-NQS ground state (tdvp_corr.py GS_CACHE.npz: the SAME state TDVP evolves) and
our production PP-NQS state.  zz channel, source at the origin, t = 0 ... T_MAX on the 0.05 grid.
    python3 trotterW_nqs.py J2 DT [T_MAX] -> exactW/trotterW_J2{00,05}_dt{DT}.csv (state,mode,t,dx,dy,Re,Im,err)
"""
import os, sys, itertools, numpy as np, pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

H_ = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H_); L = 4; N = L * L; c = 0; NF = 1 << N
J2 = float(sys.argv[1]); DT = float(sys.argv[2]); TMAX = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
tagJ = f"{int(round(10 * J2)):02d}"; EVERY = int(round(0.05 / DT)); NSTEP = int(round(TMAX / DT)); NS = 2000; NTASK = 4
TS = np.round(np.arange(0, NSTEP + 1, EVERY) * DT, 3)

# ---------------------------------------------------------------- Strang factors in PP order
T = [l.split() for l in open(os.path.join(H_, "exactW", f"terms_{'j1j2_05' if J2 > 0 else 'square_00'}.txt"))]
allst = np.arange(NF, dtype=np.int64); FAC = []
SNAKE = J2 == 0                                                         # LATTICE=square (J2 = 0) uses PauliNQS snake site order
snake_bit = [((q // L) * L + (q % L if (q // L) % 2 == 0 else L - 1 - q % L)) for q in range(N)]
remap_mask = lambda mm: sum(1 << snake_bit[q] for q in range(N) if (mm >> q) & 1) if SNAKE else mm
for txt, z, x, h in T:
    z, x, h = remap_mask(int(z)), remap_mask(int(x)), float(h); m = z | x; i, j = [q for q in range(N) if (m >> q) & 1]
    same = ((allst >> i) & 1) == ((allst >> j) & 1)
    if z and x:   kind, ph = "YY", np.where(same, -1.0, 1.0)            # Y_iY_j|s> = (-1 if s_i == s_j else +1) |s ^ m>
    elif x:       kind, ph = "XX", np.ones(NF)
    else:         kind, ph = "ZZ", np.where(same, 1.0, -1.0)
    FAC.append((kind, allst ^ m, ph, h * DT / 2))
SEQ = FAC + FAC[::-1]                                                    # palindromic Strang step

def apply_V(Mv, sign):                                                   # sign -1: V = e^{-i phi P} ...; +1: V^dagger (palindrome)
    for kind, perm, ph, phi in SEQ:
        Pv = ph * Mv if kind == "ZZ" else ph * Mv[:, perm]
        Mv = np.cos(phi) * Mv + sign * 1j * np.sin(phi) * Pv
    return Mv

# ---------------------------------------------------------------- states (Sz = 0 sector, embedded in the full space)
basis = np.array([sum(1 << q for q in cc) for cc in itertools.combinations(range(N), N // 2)], dtype=np.int64)
index = {int(s): k for k, s in enumerate(basis)}
site = lambda x, y: (x % L) + L * (y % L)
bonds = [(tuple(sorted((site(x, y), site(x + dx, y + dy)))), Jb) for x in range(L) for y in range(L)
         for (dx, dy), Jb in (((1, 0), 1.0), ((0, 1), 1.0), ((1, 1), J2), ((1, -1), J2)) if Jb != 0]
def hamiltonian():
    rows, cols, vals = [], [], []; diag = np.zeros(len(basis))
    for (i, j), J in dict(bonds).items():
        par = ((basis >> i) & 1) == ((basis >> j) & 1); diag += J * np.where(par, 1.0, -1.0)
        for k in np.nonzero(~par)[0]:
            rows.append(index[int(basis[k] ^ ((1 << i) | (1 << j)))]); cols.append(k); vals.append(2.0 * J)
    n = len(basis)
    return csr_matrix((vals, (rows, cols)), shape=(n, n)) + csr_matrix((diag, (np.arange(n), np.arange(n))), shape=(n, n))
Hm = hamiltonian(); w, v = eigsh(Hm, k=1, which="SA"); psi_ex = v[:, 0].astype(complex)
xy = np.array([(q % L, q // L) for q in range(N)]); sublA = np.array([(a + b) % 2 == 0 for a, b in xy])
marshall = (-1.0) ** np.array([sum(((s >> q) & 1) for q in range(N) if sublA[q]) for s in basis])
def from_julia(f, snake=False):        # dump_projected.jl: bit q = site q+1 in the Julia lattice order: j1j2 x + L y, square SNAKE order
    remap = [((q // L) * L + (q % L if (q // L) % 2 == 0 else L - 1 - q % L)) for q in range(N)] if snake else list(range(N))
    psi = np.zeros(len(basis), complex)
    for i, re, im in np.loadtxt(f):
        i = int(i); j = sum(1 << remap[q] for q in range(N) if (i >> q) & 1)
        k = index.get(j)
        if k is not None: psi[k] = re + 1j * im
    return psi
def from_netket(f):
    z = np.load(f); pos = np.round(z["pos"]).astype(int); bit = (pos[:, 0] % L) + L * (pos[:, 1] % L); psi = np.zeros(len(basis), complex)
    for row, a in zip(z["states"], z["psi0"]): psi[index[int(sum(1 << int(bit[q]) for q in range(N) if row[q] > 0))]] = a
    return max((psi, psi * marshall), key=lambda p: abs(np.vdot(psi_ex, p / np.linalg.norm(p))))
states = {"exact": psi_ex}
ONLY = os.environ.get("STATES", "").split()                              # optional: run only these states (parallel processes)
f_td = os.path.join(B, "tdvp", f"gs_L4_J2{J2}_a4_ns2000_s1.msgpack.npz")
if os.path.isfile(f_td): states["tdvp_gs"] = from_netket(f_td)
f_ours = os.path.join(H_, "exactW", f"psi_ours_{'j1j2_05' if J2 > 0 else 'square_00'}.txt")
if os.path.isfile(f_ours): states["ours"] = from_julia(f_ours, snake=(J2 == 0))
states = {k_: p for k_, p in states.items() if not ONLY or k_ in ONLY}
for k_, p in states.items():
    p /= np.linalg.norm(p); E = np.real(np.vdot(p, Hm @ p))
    print(f"J2={J2} dt={DT} state {k_:8s}: E/N = {E / N / 4:.6f} (S.S), dE {100 * (E - w[0]) / abs(w[0]):+.4f} %, fidelity {abs(np.vdot(psi_ex, p)) ** 2:.6f}", flush=True)

Zf = np.array([np.where((allst >> q) & 1, 1.0, -1.0) for q in range(N)])   # Z_q on the full space (global flip is harmless here)
rows = []; rng = np.random.default_rng(12345)
for name, psi in states.items():
    full = np.zeros(NF, complex); full[basis] = psi
    Phi = Zf * full[None, :]                                             # rows j: Z_j psi
    p = np.abs(psi) ** 2; p /= p.sum()
    for n in range(NSTEP + 1):
        if n > 0: Phi = apply_V(Phi, -1.0)
        if n % EVERY: continue
        A = Zf[c][None, :] * Phi
        for _ in range(n): A = apply_V(A, +1.0)                          # A_j = V^{dag n} Z_c V^n Z_j psi
        t = round(n * DT, 3); Asec = A[:, basis]                          # samples live in the Sz = 0 sector, as in PP-NQS
        Cex = Asec @ np.conj(psi)
        for j in range(N): rows.append((name, "exact_sums", t, *((xy[j] - xy[c]) % L), Cex[j].real, Cex[j].imag, 0.0))
        if name != "exact":
            for task in range(1, NTASK + 1):
                s = rng.choice(len(basis), size=NS, p=p); K = Asec[:, s] / psi[s][None, :]
                m = K.mean(1); e = np.sqrt((K.real.var(1, ddof=1) + K.imag.var(1, ddof=1)) / NS)
                for j in range(N): rows.append((name, f"task{task}", t, *((xy[j] - xy[c]) % L), m[j].real, m[j].imag, e[j]))
        print(f"  {name}: t = {t:.2f} done", flush=True)
D = pd.DataFrame(rows, columns=["state", "mode", "t", "dx", "dy", "Re", "Im", "err"])
out = os.path.join(H_, "exactW", f"trotterW_J2{tagJ}_dt{DT}" + ("_" + "_".join(ONLY) if ONLY else "") + ".csv"); D.to_csv(out, index=False); print("wrote", out)
