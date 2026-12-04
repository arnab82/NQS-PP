#!/usr/bin/env python3
"""digitize_j205_literature.py -- published spectra of the square J1-J2 model at J2/J1 = 0.5 (user 2026-11-30: compare PP-NQS with them).

  fb6   Ferrari & Becca, PRB 98, 100405(R) (2018), arXiv:1805.09287, Supplemental Fig. 5 (page 8): 6x6, J2/J1 = 0.5,
        colour maps of S(q,w) from VMC ("Variational", img-000) and exact Lanczos (img-007), 550x349 px, w = 0..5 J1,
        log colour bar 1e-3 .. 10^0.647 (17x349 px, img-001 / img-008; tick labels at 30.08 pt per decade, pdftotext -bbox).
        11 equal columns along (pi/2,pi/2)-(pi,0)-(pi,pi)-(pi/2,pi/2)-(0,0)-(0,pi) on the 6x6 grid.
  yu12  Yu, Wang, Dong, Yao & Li, PRB 98, 134410 (2018), arXiv:1805.07915, Fig. 3(b) (page 4): VMC (Z2 RVB mean field),
        12x12, J2 = 0.5 J1, raster img-001 (795x672 px, stored upside down), linear colour bar 0..10, w = 0..4 J1,
        19 columns (Gamma-(pi,0)-(pi,pi)-Gamma, 6 steps per segment, columns centred on the momenta).
  tu    Tu et al., PRX Quantum 5, 010335 (2024), arXiv:2307.08083, Fig. 5 (page 9): iPEPS lowest excited state, J2 = 0.5,
        D = 3 (orange open squares, 16x16 momentum grid) and D = 4 (red triangles, 8x8 grid); raster img-000 (1713x828 px).
        Path M(pi,0)-X(pi,pi)-S(pi/2,pi/2)-Gamma-M(pi,0)-S, gridlines at E = 0..2.5 and at the path nodes.
        NOTE: their labels M = (pi,0), X = (pi,pi) are swapped relative to ours.

Rule for the heat maps (as digitize_ferrari_becca_fig3.py): per column the profile of intensity against w; "lowest" = the lowest
local maximum with >= 20 % of the column's peak intensity (our band-selection rule), "top" = the strongest maximum.
Every pick is drawn back onto its source image (check_*.png) for a visual check.
    python3 -I digitize_j205_literature.py <download dir with fb/ yu/ tu/ img-NNN.png>   -> lit_j205_peaks.csv
"""
import os, sys, numpy as np, pandas as pd
from PIL import Image, ImageDraw
PI = np.pi; D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "checks_j205"); os.makedirs(OUTD, exist_ok=True)
rows = []

def maxima(w, I, frac=0.20):
    """local maxima of I(w) on a plateau-tolerant profile; returns lowest (>= frac of max) and top"""
    I = np.asarray(I, float); n = len(I); pk = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and np.isclose(I[j + 1], I[i], rtol=1e-6, atol=1e-12): j += 1      # plateau i..j
        left = I[i - 1] if i > 0 else -np.inf; right = I[j + 1] if j + 1 < n else -np.inf
        if I[i] > left and I[i] > right: pk.append(((w[i] + w[j]) / 2, I[i]))
        i = j + 1
    if not pk: return np.nan, np.nan, []
    Imax = max(p[1] for p in pk); low = min(p[0] for p in pk if p[1] >= frac * Imax); top = max(pk, key=lambda p: p[1])[0]
    return low, top, pk

# ---------------------------------------------------------------- fb6: Ferrari & Becca Suppl. Fig. 5
def fb6():
    path6 = [(2 * PI / 3, PI / 3), (PI, 0), (PI, PI / 3), (PI, 2 * PI / 3), (PI, PI), (2 * PI / 3, 2 * PI / 3), (PI / 3, PI / 3), (0, 0), (0, PI / 3), (0, 2 * PI / 3), (0, PI)]
    for meth, (hm, cb) in {"VMC": (0, 1), "Lanczos": (7, 8)}.items():
        A = np.asarray(Image.open(os.path.join(D, "fb", f"img-{hm:03d}.png")).convert("RGB")).astype(float)
        C = np.asarray(Image.open(os.path.join(D, "fb", f"img-{cb:03d}.png")).convert("RGB")).astype(float)[:, 6:11].mean(axis=1)
        logC = 0.647 - 3.647 * (np.arange(len(C)) + 0.5) / len(C)          # top 10^0.647 .. bottom 10^-3
        Hh, W = A.shape[:2]; w = 5.0 * (1 - (np.arange(Hh) + 0.5) / Hh)
        im = Image.open(os.path.join(D, "fb", f"img-{hm:03d}.png")).convert("RGB"); dr = ImageDraw.Draw(im)
        for i, (kx, ky) in enumerate(path6):
            x0 = int(i * W / 11 + 0.25 * W / 11); x1 = int((i + 1) * W / 11 - 0.25 * W / 11)
            col = A[:, x0:x1, :].mean(axis=1)
            d = ((col[:, None, :] - C[None, :, :]) ** 2).sum(-1); lg = logC[d.argmin(1)]
            lg[d.min(1) > 900] = -9                                            # far from every colour-bar entry (black background, text)
            I = 10 ** lg; low, top, pk = maxima(w, I)
            if (kx, ky) == (0, 0): low = top = np.nan
            rows.append(dict(source="Ferrari & Becca 2018 Suppl. Fig. 5", method=meth, L=6, D=np.nan, kx=kx, ky=ky, omega=low, top=top))
            for o in (low,):
                if np.isfinite(o): y = int((1 - o / 5) * Hh); dr.line([(x0, y), (x1, y)], fill=(0, 255, 0), width=2)
        im.save(os.path.join(OUTD, f"check_fb6_{meth}.png"))

# ---------------------------------------------------------------- yu12: Yu et al. Fig. 3(b)
def yu12():
    im0 = Image.open(os.path.join(D, "yu", "img-001.png")).convert("RGB"); A = np.asarray(im0).astype(float)
    # heat-map box (stored upside down: row 0 side = w = 0): navy background (0, 0, 128-ish)
    navy = (A[..., 2] > 90) & (A[..., 0] < 60) & (A[..., 1] < 80)
    xs_ = np.where(navy.mean(0) > 0.5)[0]; ys_ = np.where(navy[:, xs_.min():xs_.min() + 200].mean(1) > 0.5)[0]
    hx0, hx1 = xs_.min(), xs_[xs_ < 700].max(); hy0, hy1 = ys_.min(), ys_.max()
    cbx = np.where(navy[:, 700:].mean(0) > 0.05)[0] + 700                   # colour bar columns
    cby = np.where(navy[:, cbx.mean().astype(int)])[0]
    cb = A[hy0:hy1 + 1, int(cbx.min()) + 4:int(cbx.max()) - 3, :].mean(axis=1)   # colour bar, row 0 = 0.00, last = 10.0
    valC = 10.0 * np.arange(len(cb)) / (len(cb) - 1)
    Hh = hy1 - hy0 + 1; w = 4.0 * (np.arange(Hh) + 0.5) / Hh                # stored row -> w (row 0 = w 0)
    step = (hx1 - hx0) / 18.0
    def k_of(i):
        if i <= 6: return (i * PI / 6, 0.0)
        if i <= 12: return (PI, (i - 6) * PI / 6)
        return ((18 - i) * PI / 6, (18 - i) * PI / 6)
    dr = ImageDraw.Draw(im0)
    for i in range(19):
        xc = hx0 + i * step; xa = [int(round(xc + d)) for d in (-12, -9, -6, 6, 9, 12) if hx0 <= xc + d <= hx1]   # avoid the white node lines
        col = A[hy0:hy1 + 1, xa, :].mean(axis=1)
        d = ((col[:, None, :] - cb[None, :, :]) ** 2).sum(-1); I = valC[d.argmin(1)]
        I = np.where(w > 3.4, 0.0, I) if i <= 3 else I                       # "(b)" panel label at the bottom left
        low, top, pk = maxima(w, I, frac=0.5); kx, ky = k_of(i)
        if I.max() < 1.0: low = top = np.nan                                 # too faint to read on the 0-10 linear scale
        if i in (0, 18): low = top = np.nan                                  # Gamma: no weight
        rows.append(dict(source="Yu et al. 2018 Fig. 3(b)", method="VMC", L=12, D=np.nan, kx=kx, ky=ky, omega=low, top=top))
        if np.isfinite(low): y = int(hy0 + low / 4 * Hh); dr.line([(xc - 12, y), (xc + 12, y)], fill=(255, 0, 255), width=3)
    print(f"yu12 box x {hx0}-{hx1}, y {hy0}-{hy1}, colour bar x {cbx.min()}-{cbx.max()}")
    im0.save(os.path.join(OUTD, "check_yu12.png"))

# ---------------------------------------------------------------- tu: Tu et al. Fig. 5 markers
def tu():
    im0 = Image.open(os.path.join(D, "tu", "img-000.png")).convert("RGB"); A = np.asarray(im0).astype(int)
    R, G, B = A[..., 0], A[..., 1], A[..., 2]
    orange = (R > 200) & (G > 90) & (G < 170) & (B < 110); red = (R > 200) & (G < 60) & (B < 60)
    # gridlines (light grey) -> y calibration: E = 0 axis and E = 2.5 top; x nodes
    grey = (abs(R - G) < 8) & (abs(G - B) < 8) & (R > 200) & (R < 235)
    gy = np.where(grey[:, 300:1000].mean(1) > 0.5)[0]; gx = np.where(grey[100:700, :].mean(0) > 0.5)[0]
    def runs(v):
        out = []; s = v[0]
        for a, b in zip(v[:-1], v[1:]):
            if b != a + 1: out.append((s + a) / 2); s = b
        out.append((s + v[-1]) / 2); return np.array(out)
    gy, gx = runs(gy), runs(gx)
    print("tu gridlines y:", np.round(gy, 1), " x:", np.round(gx, 1))
    # y: gridlines at E = 0.5 .. 2.0 (the E = 0 and 2.5 lines are the axis/frame); fit E = a + b*y
    Ey = np.array([2.0, 1.5, 1.0, 0.5]) if len(gy) == 4 else None
    b, a = np.polyfit(gy[-4:], [2.0, 1.5, 1.0, 0.5], 1) if Ey is None else np.polyfit(gy, Ey, 1)
    E_of = lambda y: a + b * y
    # x: node positions = frame left edge, gridlines; nodes M, (mid), X, S, Gamma, (mid), M, S
    nodesx = np.sort(np.concatenate([gx]))
    print("tu node x used:", nodesx)
    # path nodes (their labels) and the pixel x of each; the left frame (M) and right frame (S) from the plot frame
    frame = (R < 60) & (G < 60) & (B < 60)
    fx = np.where(frame[100:700, :].mean(0) > 0.8)[0]; xL, xR = fx.min(), fx.max()
    X = sorted([xL] + list(gx) + [xR])                                        # M, mid, X, S, Gamma, mid, M, S
    print("tu x nodes:", np.round(X, 1))
    seg = [((PI, 0), (PI, PI), X[0], X[2]), ((PI, PI), (PI / 2, PI / 2), X[2], X[3]), ((PI / 2, PI / 2), (0, 0), X[3], X[4]),
           ((0, 0), (PI, 0), X[4], X[6]), ((PI, 0), (PI / 2, PI / 2), X[6], X[7])]
    dr = ImageDraw.Draw(im0); seen = set()
    for (p0, p1, x0, x1) in seg:
        p0, p1 = np.array(p0), np.array(p1); nstep = int(round(np.abs(p1 - p0).max() / (PI / 8)))
        for j in range(nstep + 1):
            k = p0 + (p1 - p0) * j / nstep; key = (round(k[0], 6), round(k[1], 6))
            if key in seen: continue
            seen.add(key); xc = x0 + (x1 - x0) * j / nstep
            for mask, Dv, lab in ((orange, 3, "square"), (red, 4, "triangle")):
                ylo = 285 if 1075 < xc < 1475 else 0                          # legend box (top right) excluded
                val = np.nan
                if lab == "square":
                    xs = [int(round(xc + d)) for d in (-1, 0, 1)]
                    yy = np.where(mask[ylo:, xs].any(axis=1))[0] + ylo; rr = []
                    if len(yy):
                        s_ = yy[0]
                        for u, v in list(zip(yy[:-1], yy[1:])) + [(yy[-1], yy[-1] + 2)]:
                            if v != u + 1: rr.append((s_, u)); s_ = v
                    thin = [r for r in rr if r[1] - r[0] <= 6]
                    pairs = [(r1, r2) for r1 in thin for r2 in thin if 22 <= r2[0] - r1[0] <= 32 and mask[r1[1] + 2:r2[0] - 1, xs].mean() < 0.2]
                    cands = []
                    if pairs:
                        best = min(pairs, key=lambda pr: mask[pr[0][1] + 2:pr[1][0] - 1, xs].mean()); cands.append((best[0][0] + best[1][1]) / 2)
                if lab == "square":
                    # hollow square ~28 px: its left and right edges are vertical orange runs of 22-34 px; D = 2 circles
                    # (filled, ~20 px) and the D = 2 connecting line never reach +-11..15 px from the centre column
                    cen = []
                    for dx in list(range(-16, -10)) + list(range(11, 17)):
                        xx = int(round(xc + dx))
                        if xx < 0 or xx >= mask.shape[1]: continue
                        yy = np.where(mask[ylo:, xx])[0] + ylo
                        if not len(yy): continue
                        s_ = yy[0]
                        for u, v in list(zip(yy[:-1], yy[1:])) + [(yy[-1], yy[-1] + 2)]:
                            if v != u + 1:
                                if 22 <= u - s_ + 1 <= 34: cen.append((s_ + u) / 2)
                                s_ = v
                    if len(cen) >= 2: cands.append(float(np.median(cen)))
                    def perim(yc):   # orange pixels on the outline of a 28-px square centred at (xc, yc)
                        x0i, x1i, y0i, y1i = int(xc - 14), int(xc + 14), int(yc - 14), int(yc + 14); sc = 0
                        for yy_ in (y0i - 1, y0i, y0i + 1, y1i - 1, y1i, y1i + 1): sc += mask[yy_, x0i:x1i + 1].sum()
                        for xx_ in (x0i - 1, x0i, x0i + 1, x1i - 1, x1i, x1i + 1): sc += mask[y0i:y1i + 1, xx_].sum()
                        return sc
                    if cands: val = E_of(max(cands, key=perim))
                else:
                    x0_, x1_ = int(xc) - 18, int(xc) + 19
                    sub = red[ylo:, max(0, x0_):x1_]; ys2, xs2 = np.where(sub)
                    if len(ys2) > 15: val = E_of(ylo + (ys2.min() + ys2.max()) / 2)
                if np.isfinite(val):
                    rows.append(dict(source="Tu et al. 2024 Fig. 5", method="iPEPS", L=np.nan, D=Dv, kx=k[0], ky=k[1], omega=val, top=np.nan))
                    yc_ = (val - a) / b; dr.ellipse([xc - 4, yc_ - 4, xc + 4, yc_ + 4], outline=(0, 160, 0), width=3)
    im0.save(os.path.join(OUTD, "check_tu.png"))

if __name__ == "__main__":
    fb6(); yu12(); tu()
    df = pd.DataFrame(rows); out = os.path.join(HERE, "lit_j205_peaks.csv"); df.to_csv(out, index=False); print("wrote", out, len(df), "rows")
    print(df.round(3).to_string())
