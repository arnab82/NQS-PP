"""fb_path.py -- the Ferrari & Becca (2018, Fig. 3) momentum path and arc-length coordinate (shared by the heat-map scripts)."""
import numpy as np
PI = np.pi
NODES = [(PI / 2, PI / 2), (PI, 0), (PI, PI), (PI / 2, PI / 2), (0, 0), (0, PI)]
NLAB = [r"$(\frac{\pi}{2},\frac{\pi}{2})$", r"$(\pi,0)$", r"$(\pi,\pi)$", r"$(\frac{\pi}{2},\frac{\pi}{2})$", r"$(0,0)$", r"$(0,\pi)$"]
def arcpos(kx, ky):
    """arc length of (kx, ky) (or a periodic image) on the path; None if not on it"""
    x0 = 0.0
    for a, b in zip(NODES[:-1], NODES[1:]):
        a, b = np.array(a), np.array(b); seg = np.linalg.norm(b - a)
        for img in ((kx, ky), (kx - 2 * PI, ky), (kx, ky - 2 * PI), (kx - 2 * PI, ky - 2 * PI)):
            img = np.array(img); s = np.dot(img - a, b - a) / seg ** 2
            if -1e-9 <= s <= 1 + 1e-9 and np.linalg.norm(a + s * (b - a) - img) < 1e-6: return x0 + s * seg
        x0 += seg
    return None
def fb_path(L):
    """lattice momenta of the L×L grid on the path, their arc length, and the node positions"""
    x0, ticks, pts, xs = 0.0, [0.0], [], []
    for a, b in zip(NODES[:-1], NODES[1:]):
        a, b = np.array(a), np.array(b); seg = np.linalg.norm(b - a); sel = []
        for m in range(L):
            for n in range(L):
                k = 2 * PI * np.array([m, n]) / L
                for img in (k, k - [2 * PI, 0], k - [0, 2 * PI], k - [2 * PI, 2 * PI]):
                    s = np.dot(img - a, b - a) / seg ** 2
                    if -1e-9 <= s <= 1 + 1e-9 and np.linalg.norm(a + s * (b - a) - img) < 1e-7: sel.append((round(s, 9), (round(k[0], 9), round(k[1], 9))))
        for s, k in sorted(set(sel)):
            if xs and np.isclose(x0 + s * seg, xs[-1]): continue
            pts.append(k); xs.append(x0 + s * seg)
        x0 += seg; ticks.append(x0)
    return pts, np.array(xs), ticks
