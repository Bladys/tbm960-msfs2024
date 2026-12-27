"""python pixel.py <tout.npz> <dossier textures> "centre;dir;large" u,v ... [rapport h/l .6667] : ce que chaque pixel de regarde.py voit (piece, matiere, normale, UV, couleur, rugosite, relief)"""
import numpy as np, sys, os; from PIL import Image
Z = np.load(sys.argv[1]); P, N, U, K, M, no, ma = (Z[k] for k in ("P", "N", "U", "K", "M", "noms", "mats")); c, d, l = sys.argv[3].split(";"); c = np.array([float(x) for x in c.split(",")]); d = np.array([float(x) for x in d.split(",")]); d /= np.linalg.norm(d); l = float(l)
r = np.cross([0, 1, 0], d); r /= np.linalg.norm(r); h = np.cross(d, r); E1, E2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; T = {}
def im(n):
    if n not in T: f = os.path.join(sys.argv[2], n); T[n] = np.asarray(Image.open(f).convert("RGBA")).astype(float) if os.path.exists(f) else None
    return T[n]
def lu(a, u):
    if a is None: return "-"
    S = a.shape[0]; x, y = (u[0] % 1) * S - .5, (1 - u[1] % 1) * S - .5; i, j = int(np.floor(x)), int(np.floor(y)); f, g = x - i, y - j; w = lambda y, x: a[y % S, x % S]; v = (w(j, i) * (1 - f) + w(j, i + 1) * f) * (1 - g) + (w(j + 1, i) * (1 - f) + w(j + 1, i + 1) * f) * g; return np.round(v[:3]).astype(int).tolist()
for s in sys.argv[4:]:
    u, v = (float(x) for x in s.split(",")); o = c + d * l * 70 / 36; g = c + r * (u - .5) * l + h * (.3333 - v) * l; D = g - o; D /= np.linalg.norm(D)
    pv = np.cross(D, E2); de = (E1 * pv).sum(1); t = o - P[:, 0]
    with np.errstate(all="ignore"): a = (t * pv).sum(1) / de; q = np.cross(t, E1); b = (q @ D) / de; z = (E2 * q).sum(1) / de
    k = np.nonzero((abs(de) > 1e-12) & (a >= 0) & (b >= 0) & (a + b <= 1) & (z > 0))[0]; k = k[np.argsort(z[k])][:3]; print(s)
    for i in k:
        w = np.array([1 - a[i] - b[i], a[i], b[i]]); n = w @ N[i]; n /= np.linalg.norm(n); uv = w @ U[i]; fa = np.cross(E1[i], E2[i]); fa /= np.linalg.norm(fa); m = str(ma[M[i]]); print("   %.3f %s | %s" % (z[i] - z[k[0]], no[K[i]], m), "pt", np.round(o + D * z[i], 2).tolist(), "n", np.round(n, 3).tolist(), "face", np.round(fa, 3).tolist(), "uv", np.round(uv, 4).tolist(), "tri", i, *(("%s %s" % (e, lu(im(m + "_" + e + ".png"), uv))) for e in ("ALBD", "COMP", "NORM")))
