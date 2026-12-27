import numpy as np, sys
from collections import Counter
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/capot/"; T = 2048
for k in sys.argv[1:]:
    d = np.load(D + "k_%s.npz" % k); u = d["u"].astype(float) * T; p = d["p"].astype(float); o = d["o"]; noms = d["noms"]; m = d["m"]
    lo = np.floor(u.min(1)).astype(int); hi = np.ceil(u.max(1)).astype(int); tri = np.full((T, T), -1, np.int32); pos = np.zeros((T, T, 3), np.float32); C = Counter(); ex = {}
    a, b, c = u[:, 0], u[:, 1], u[:, 2]; det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    for i in np.nonzero(np.abs(det) > .05)[0]:
        x0, y0 = np.maximum(lo[i], 0); x1, y1 = np.minimum(hi[i], T); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        if not X.size: continue
        w1 = ((X - a[i, 0]) * (c[i, 1] - a[i, 1]) - (c[i, 0] - a[i, 0]) * (Y - a[i, 1])) / det[i]; w2 = ((b[i, 0] - a[i, 0]) * (Y - a[i, 1]) - (X - a[i, 0]) * (b[i, 1] - a[i, 1])) / det[i]; q = (w1 > 1e-3) & (w2 > 1e-3) & (w1 + w2 < .999)
        if not q.any(): continue
        J, I = np.nonzero(q); xx, yy = I + x0, J + y0; P = p[i, 0] + w1[q][:, None] * (p[i, 1] - p[i, 0]) + w2[q][:, None] * (p[i, 2] - p[i, 0]); t = tri[yy, xx]; r = t >= 0
        if r.any():
            e = np.linalg.norm(pos[yy, xx] - P, axis=1); f = r & (e > .25)
            for z in np.nonzero(f)[0]:
                g = (str(noms[o[i]]), str(m[i]), str(noms[o[t[z]]]), str(m[t[z]]))
                if g[0].startswith("CAPOT") or g[0].startswith(("PORTE", "BANDE", "VIROLE")) or g[2].startswith(("CAPOT", "PORTE", "BANDE", "VIROLE")): C[g] += 1; ex.setdefault(g, []).append((P[z], pos[yy[z], xx[z]].copy()))
        tri[yy, xx] = i; pos[yy, xx] = P
    print("==", k, "pixels (2048) partages par deux endroits eloignes de plus de 0,25 po, panneaux de peau :", sum(C.values()))
    for g, n in C.most_common(8): e = ex[g]; A = np.array([q[0] for q in e]); B = np.array([q[1] for q in e]); print("  %6d" % n, g, "x %.1f a %.1f y %.1f a %.1f a %.1f a %.1f" % (A[:, 0].min(), A[:, 0].max(), A[:, 1].min(), A[:, 1].max(), A[:, 2].min(), A[:, 2].max()), "ecart median %.2f" % np.median(np.linalg.norm(A - B, axis=1)))
