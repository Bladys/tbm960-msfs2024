# ou se trouvent les pixels partages de la peau : amas par endroit
import numpy as np, sys
from collections import Counter
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/capot/"; T = 2048; k = sys.argv[1]
d = np.load(D + "k_%s.npz" % k); u = d["u"].astype(float) * T; p = d["p"].astype(float); o = d["o"]; noms = d["noms"]; m = d["m"]
q0 = np.isin(noms[o], ("CAPOT_AV_SUP", "CAPOT_AV_INF", "CAPOT_INF", "PORTE_G", "PORTE_D", "BANDE_CENTRALE", "VIROLE_AR")); I0 = np.nonzero(q0)[0]
f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); f /= np.maximum(np.linalg.norm(f, axis=1), 1e-9)[:, None]
lo = np.floor(u.min(1)).astype(int); hi = np.ceil(u.max(1)).astype(int); tri = np.full((T, T), -1, np.int32); pos = np.zeros((T, T, 3), np.float32); L = []
a, b, c = u[:, 0], u[:, 1], u[:, 2]; det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
for i in I0:
    if abs(det[i]) <= .05: continue
    x0, y0 = np.maximum(lo[i], 0); x1, y1 = np.minimum(hi[i], T); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
    if not X.size: continue
    w1 = ((X - a[i, 0]) * (c[i, 1] - a[i, 1]) - (c[i, 0] - a[i, 0]) * (Y - a[i, 1])) / det[i]; w2 = ((b[i, 0] - a[i, 0]) * (Y - a[i, 1]) - (X - a[i, 0]) * (b[i, 1] - a[i, 1])) / det[i]; q = (w1 > 1e-3) & (w2 > 1e-3) & (w1 + w2 < .999)
    if not q.any(): continue
    J, I = np.nonzero(q); xx, yy = I + x0, J + y0; P = p[i, 0] + w1[q][:, None] * (p[i, 1] - p[i, 0]) + w2[q][:, None] * (p[i, 2] - p[i, 0]); t = tri[yy, xx]
    for z in np.nonzero((t >= 0) & (np.linalg.norm(pos[yy, xx] - P, axis=1) > .25))[0]: L.append((i, t[z], *P[z], *pos[yy[z], xx[z]], xx[z], yy[z]))
    tri[yy, xx] = i; pos[yy, xx] = P
L = np.array(L); print(len(L), "pixels")
key = Counter()
ex = {}
for r in L:
    g = (str(noms[o[int(r[0])]]), "%d,%d,%d" % tuple(np.round(r[2:5] / 4) * 4), "%d,%d,%d" % tuple(np.round(r[5:8] / 4) * 4), "bas" if r[9] < T / 2 else "haut de l'image"); key[g] += 1; ex.setdefault(g, r)
for g, n in key.most_common(28):
    r = ex[g]; print("%5d" % n, g, "normales", f[int(r[0])].round(2), f[int(r[1])].round(2))
if len(sys.argv) > 2:
    print("detail"); vu = Counter()
    for r in L:
        i, j = int(r[0]), int(r[1])
        if r[9] < T / 2: continue
        vu[(i, j)] += 1
    for (i, j), n in vu.most_common(12):
        print(n, noms[o[i]], m[i], m[j], "A", p[i].round(2).tolist(), "n", f[i].round(2), "| B", p[j].round(2).tolist(), "n", f[j].round(2))
