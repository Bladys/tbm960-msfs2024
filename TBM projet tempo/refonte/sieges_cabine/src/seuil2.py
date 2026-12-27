import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from cabine_morceaux import morceaux
K = regarde((1.75, .10, -5.05), (.55, -.40, -5.45), .16); S = charge(["FUSELAGE"], scene.OUVERT, lambda a, m: not a.startswith(("IMMAT", "GPU_CABLE", "CABLE_PP", "WINDSHIELD"))); im, Q, X = rend(S, K, 1200, 700, None, x2=1, cle=(.75, .45, .35), force=.45, expo=1.5, fond=(1, 0, 1)); A = np.asarray(im).astype(int); q = Q.reshape(A.shape[:2]); tri = np.concatenate([s["V"] for s in S]); uv = np.concatenate([s["UV"] for s in S]); t = X[..., 0].astype(int).reshape(q.shape); u, v = X[..., 1].reshape(q.shape), X[..., 2].reshape(q.shape)
def point(x, y): w = np.array((1 - u[y, x] - v[y, x], u[y, x], v[y, x])); return w @ tri[t[y, x]], w @ uv[t[y, x]]
for x in (150, 250, 400, 550, 660):
    y0 = int(352 + (x - 120) * (262 - 352) / (685 - 120)); c = [(A[y, x, 0] - A[y, x, 2], y) for y in range(y0 - 12, y0 + 13)]; y = max(c)[1]; p, w = point(x, y); s = S[q[y, x]]; e = 0
    while A[y + e, x, 0] - A[y + e, x, 2] > 20: e += 1
    print(x, y, s["noeud"], s["mat"], "place", p.round(4), "couleur", A[y, x], "atlas px", (w * 4096).round(), "| dessous", S[q[y + 4, x]]["noeud"], S[q[y + 4, x]]["mat"], point(x, y + 4)[0].round(4), "| dessus", S[q[y - 4, x]]["noeud"], S[q[y - 4, x]]["mat"], point(x, y - 4)[0].round(4))
