"""sym_frame.py -- plaquette frame u covariant under the Néel-preserving group G' (≅ C4v):
{E, C2, md, md'} and {C4, C4³, mx, my} × global spin flip, on the plaquette corners (0,0),(1,0),(0,1),(1,1).
u ρ'(g) = ρ(g) u, ρ = permutation(+flip) rep on physical configs, ρ' = monomial rep on frame configs (induced from
stabiliser characters), u S^z-conserving, u|Néel⟩ = φ0 (plaquette singlet; reference E −0.4375 kept).
Construction: P = avg_g ρ(g) u0 ρ'(g)ᵀ (u0 = paper frame, plaq_ed.py 0.5), polar factor. Writes u_sym.txt/.npy, usym_rho.npy."""
import numpy as np, itertools
u0 = np.loadtxt("u_J2_0.5.txt"); corner = [(0, 0), (1, 0), (0, 1), (1, 1)]; NEEL = 0b0110
ops = {"E": (lambda x, y: (x, y), 0), "C2": (lambda x, y: (1 - x, 1 - y), 0), "md": (lambda x, y: (y, x), 0),
       "md2": (lambda x, y: (1 - y, 1 - x), 0), "C4F": (lambda x, y: (1 - y, x), 1), "C43F": (lambda x, y: (y, 1 - x), 1),
       "mxF": (lambda x, y: (1 - x, y), 1), "myF": (lambda x, y: (x, 1 - y), 1)}
names = list(ops)
def act(name, c):
    f, fl = ops[name]; b = [(c >> (3 - k)) & 1 for k in range(4)]; nb = [0] * 4
    for k, (x, y) in enumerate(corner): nb[corner.index(f(x, y))] = b[k] ^ fl
    return int("".join(map(str, nb)), 2)
perm = {g: [act(g, c) for c in range(16)] for g in names}
def Q(g): M = np.zeros((16, 16)); M[perm[g], range(16)] = 1; return M
mult = {(g, h): next(k for k in names if perm[k] == [perm[g][perm[h][c]] for c in range(16)]) for g in names for h in names}
phi0 = u0[:, NEEL]; chi0 = {g: float(np.round(phi0 @ Q(g) @ phi0)) for g in names}
orbits, seen = [], set()
for c in range(16):
    if c in seen: continue
    O = sorted({perm[g][c] for g in names}); seen |= set(O); orbits.append((c, O))
def chars(sub):
    out = []
    for signs in itertools.product((1, -1), repeat=len(sub)):
        s = dict(zip(sub, signs))
        if s["E"] == 1 and all(s[mult[(a, b)]] == s[a] * s[b] for a in sub for b in sub if mult[(a, b)] in s): out.append(s)
    return out
inv = {g: next(k for k in names if mult[(k, g)] == "E") for g in names}
def induced(choice):
    R = {g: np.zeros((16, 16)) for g in names}
    for (c0, O), lam in zip(orbits, choice):
        tr = {c: next(g for g in names if perm[g][c0] == c) for c in O}
        for g in names:
            for c in O:
                cj = perm[g][c]; R[g][cj, c] = lam[mult[(inv[tr[cj]], mult[(g, tr[c])])]]
    return R
nd = np.array([bin(c).count("1") for c in range(16)])
blocks = [np.where((nd == 0) | (nd == 4))[0], np.where((nd == 1) | (nd == 3))[0], np.where(nd == 2)[0]]
opts = [chars([g for g in names if perm[g][c0] == c0]) for c0, _ in orbits]
best = []
for choice in itertools.product(*opts):
    no = next(i for i, (c0, O) in enumerate(orbits) if NEEL in O)
    if any(choice[no][g] != chi0[g] for g in names): continue
    Rp = induced(choice)
    if any(np.abs(Rp[mult[(g, h)]] - Rp[g] @ Rp[h]).max() > 1e-12 for g in names for h in names): continue
    if not all(abs(np.trace(Rp[g][np.ix_(b, b)]) - np.trace(Q(g)[np.ix_(b, b)])) < 1e-9 for g in names for b in blocks): continue
    Pm = sum(Q(g) @ u0 @ Rp[g].T for g in names) / 8
    if np.linalg.matrix_rank(Pm, 1e-8) < 16: continue
    U_, s_, Vt = np.linalg.svd(Pm); W = U_ @ Vt
    v = W[:, NEEL] - phi0
    if np.linalg.norm(v) > 1e-6: v /= np.linalg.norm(v); W = (np.eye(16) - 2 * np.outer(v, v)) @ W
    best.append((np.trace(W.T @ u0), W, Rp, max(np.abs(Q(g) @ W - W @ Rp[g]).max() for g in names)))
best.sort(key=lambda b: -b[0]); ov, W, Rp, err = best[0]
print(f"{len(best)} valid frame(s); covariance error {err:.1e}; Néel -> singlet: {np.allclose(W[:, NEEL], phi0, atol=1e-6)}")
np.savetxt("u_sym.txt", W); np.save("u_sym.npy", W); np.save("usym_rho.npy", np.array([Rp[g] for g in names]))
