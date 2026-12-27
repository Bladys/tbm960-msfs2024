from flanc import *
k = 100; S0, S1 = 57.0, 62.4; R = {}
for v in ("877", "906", "874", "854", "873", "876", "846"):
    try: i = redresse(v, Image.open(VD + "v%s.png" % v), 22.68, S0, S1, -4.3, -1.4, k)
    except Exception as e: print(v, e); continue
    a = np.asarray(i.convert("L"), float); vide = (np.asarray(i) == 60).all(-1).mean(0) > .02
    y = -1.4 - (np.arange(a.shape[0]) + .5) / k; P = []
    for j in range(a.shape[1]):
        c = a[:, max(0, j - 3):j + 4].mean(1); c = (c - c.mean()) * np.hanning(len(c)); P.append(max(((abs(np.sum(c * np.exp(-2j * np.pi * f * y))), f, np.angle(np.sum(c * np.exp(-2j * np.pi * 5.9 * y)))) for f in (5.7, 5.8, 5.9, 6.0, 6.1)), key=lambda t: t[0]))
    ph = np.unwrap([p[2] for p in P]); am = np.array([p[0] for p in P]); sh = -ph / (2 * np.pi * 5.9); sh = sh - np.median(sh[100:200]); R[v] = sh
    print(v, "glissement des rangs (pouces, + vers le haut) par dixieme de s", [("%.2f" % sh[int((s - S0) * k)]) if not vide[int((s - S0) * k)] else "--" for s in np.arange(58.0, 62.3, .1)], "force", int(np.median(am)))
from scipy.optimize import least_squares
N = np.array([58.9, 59.05, 59.15, 59.25, 59.4, 59.6, 59.8, 60.2, 60.7, 61.2, 61.7, 62.2, 62.7, 63.2, 63.7]); VUES = [v for v in ("877", "906", "874", "854", "876", "846") if v in R]; sa = S0 + (np.arange(int((S1 - S0) * k)) + .5) / k
O = {v: np.array(mire.oeil(v), float) for v in VUES}; SF = np.linspace(58.0, 63.7, 400)
def prevu(p, v):
    D = np.interp(SF, N, np.r_[0, p[:len(N) - 1]]); o = O[v]; w = D / (o[0] - 22.68 - D); return SF + (SF - o[2]) * w, (-2.85 - o[1]) * w
def res(p):
    r = []
    for i, v in enumerate(VUES):
        a, b = prevu(p, v); m = np.r_[True, np.diff(np.maximum.accumulate(a)) > 1e-6]; q = np.interp(sa[80:480], np.maximum.accumulate(a)[m], b[m]) + p[len(N) - 1 + i]; f = R[v][80:480]; lim = {"906": 61.7, "874": 61.6}.get(v, 61.9); g = sa[80:480] < lim; r.append((q - f)[g])
    D = np.r_[0, p[:len(N) - 1]]; r.append(.004 * np.diff(np.diff(D) / np.diff(N))); return np.concatenate(r)
s = least_squares(res, np.r_[np.linspace(.05, 1, len(N) - 1), np.zeros(len(VUES))], loss="soft_l1", f_scale=.01); D = np.r_[0, s.x[:len(N) - 1]]
print("relief ajuste", [(float(a), round(float(b), 3)) for a, b in zip(N, D)]); i0 = 0
for v in VUES:
    a, b = prevu(s.x, v); m = np.r_[True, np.diff(np.maximum.accumulate(a)) > 1e-6]; q = np.interp(sa[80:460], np.maximum.accumulate(a)[m], b[m]) + s.x[len(N) - 1 + VUES.index(v)]; print(v, "ecart moyen %.3f in" % np.abs(q - R[v][80:460])[sa[80:460] < 61.6].mean())
