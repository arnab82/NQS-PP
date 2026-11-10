"""Exact 4x4 J1-J2 test of the vDBF plaquette frame (Shrikhande et al., PRX Quantum 7, 043022 (2026), Eq. 23).
Sites plaquette-major: site 4p + {0,1,2,3} = plaquette p corner (0,0),(1,0),(0,1),(1,1)  (paper labels 1,2,3,4).
Basis bit 0 = up. Pauli rotations made Sz-conserving: Y_iX_j -> (Y_iX_j - X_iY_j)/2, X1X2X3Y4 -> P0 X1X2X3Y4 P0.
Writes u_J2_<J2>.npy/.txt (frame optimised at this J2) and psi_J2_<J2>.npy (exact ground state, plaquette-major basis)."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, scipy.linalg as la, itertools, sys
from scipy.optimize import minimize
J2 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
L = 4; N = 16
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1., -1.])
def kron(*a):
    r = np.array([[1.]])
    for m in a: r = np.kron(r, m)
    return r
def op4(d): return kron(*[d.get(i, I2) for i in range(4)])
P = [(a, b) for b in range(0, L, 2) for a in range(0, L, 2)]
corner = [(0, 0), (1, 0), (0, 1), (1, 1)]
site = {}
for p, (a, b) in enumerate(P):
    for c, (dx, dy) in enumerate(corner): site[(a + dx, b + dy)] = 4 * p + c
xy = {v: k for k, v in site.items()}
bonds1, bonds2 = set(), set()
for (x, y), i in site.items():
    for dx, dy in ((1, 0), (0, 1)): bonds1.add(tuple(sorted((i, site[((x + dx) % L, (y + dy) % L)]))))
    for dx, dy in ((1, 1), (1, -1)): bonds2.add(tuple(sorted((i, site[((x + dx) % L, (y + dy) % L)]))))
SS2 = (np.kron(X, X) + np.kron(Y, Y) + np.kron(Z, Z)).real / 4
nz = np.array([sum(b) for b in itertools.product((0, 1), repeat=4)]); P0 = np.diag((nz == 2).astype(float))
def G_pair(i, j): return ((op4({i: Y, j: X}) - op4({i: X, j: Y})) / 2)
G = [G_pair(0, 1), G_pair(2, 3), G_pair(0, 2), G_pair(1, 3), P0 @ op4({0: X, 1: X, 2: X, 3: Y}) @ P0]
def u_of(th):
    u = np.eye(16, dtype=complex)
    for t, g in zip(th, G): u = la.expm(1j * t * g) @ u
    return u.real
neel_p = np.zeros(16); neel_p[int("0110", 2)] = 1
def h_intra(J2):
    h = np.zeros((16, 16))
    for (i, j) in bonds1 | bonds2:
        if i // 4 == j // 4 == 0:
            Jb = 1.0 if (i, j) in bonds1 else J2; m = np.zeros((16, 16))
            for a, b in itertools.product(range(16), repeat=2):
                ba = [(a >> (3 - k)) & 1 for k in range(4)]; bb = [(b >> (3 - k)) & 1 for k in range(4)]
                if all(ba[k] == bb[k] for k in range(4) if k not in (i, j)): m[a, b] = SS2[2 * ba[i] + ba[j], 2 * bb[i] + bb[j]]
            h += Jb * m
    return h
hin = h_intra(J2); Szp = [op4({k: Z}).real / 2 for k in range(4)]
def eref(th):
    phi = u_of(th) @ neel_p; e = len(P) * phi @ hin @ phi; sz = [phi @ s @ phi for s in Szp]
    for (i, j) in bonds1 | bonds2:
        if i // 4 != j // 4: e += (1.0 if (i, j) in bonds1 else J2) * sz[i % 4] * sz[j % 4]
    return e / N
if J2 == 0.5: th = np.array([np.pi / 2, -np.pi / 2 - np.arctan(1 / np.sqrt(5)), -np.arctan(2), -np.pi / 2, 3 * np.pi / 4])   # closed form
else:
    best = min((minimize(eref, x0, method="Nelder-Mead", options=dict(xatol=1e-10, fatol=1e-12, maxiter=20000))
                for x0 in np.random.default_rng(1).uniform(-np.pi, np.pi, (40, 5))), key=lambda r: r.fun); th = best.x
print("angles", np.round(th, 4), " E_ref/N (S.S) =", round(eref(th), 6))
u = u_of(th); np.save(f"u_J2_{J2}.npy", u); np.savetxt(f"u_J2_{J2}.txt", u)
dim = 2 ** N; states = np.arange(dim); bits = ((states[:, None] >> (N - 1 - np.arange(N))[None, :]) & 1)
rows, cols, vals = [], [], []; diag = np.zeros(dim)
for (i, j) in bonds1 | bonds2:
    Jb = 1.0 if (i, j) in bonds1 else J2; same = bits[:, i] == bits[:, j]; diag += Jb * np.where(same, 0.25, -0.25)
    flip = states[~same] ^ ((1 << (N - 1 - i)) | (1 << (N - 1 - j))); rows.append(states[~same]); cols.append(flip); vals.append(np.full(flip.size, 0.5 * Jb))
H = sp.csr_matrix((np.concatenate(vals + [diag]), (np.concatenate(rows + [states]), np.concatenate(cols + [states]))), shape=(dim, dim))
E, V = sla.eigsh(H, k=1, which="SA"); print("E0/N =", E[0] / N); np.save(f"psi_J2_{J2}.npy", V[:, 0])
