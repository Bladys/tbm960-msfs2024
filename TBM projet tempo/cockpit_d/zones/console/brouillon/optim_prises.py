import sys, time; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/brouillon", "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils"]
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import regle_prises as E
TG = ((26, 154, -37), (35.5, 172, -18)); al = np.random.default_rng(1); from heurts import *; import prises as Q
# mots AT DISC : points de l'inscription, vus dans chaque position de la manette
X0 = np.array([(x, 187., z) for x in np.linspace(-26.5, -6.5, 8) for z in (-21.4, -19.4, -17.5)]); N0 = np.array([0, .985, .17]); LAB = []
for d in (0., -12., -23.4, 8., 16., 30.9):
    M = Q.etat(d)["CON_001"]; X = bouge(X0 + Q.ORI["CON_001"], M); n = M[:3, :3] @ N0
    for on, o in Q.yeux(X.mean(0)).items():
        dd = X - o; dd /= np.linalg.norm(dd, axis=1)[:, None]
        if (dd @ n < -.12).all(): LAB.append(("ATTEXTE", on, "%g" % d, M, np.eye(4), o, dd))
print(len(LAB), "vues des mots AT DISC"); E.RAY += LAB
def cout(x):
    x = np.asarray(x, float); lev = [(x[0:3], x[3:6]), (x[6:9], x[9:12])]; ad = (x[12:15], x[15:18])
    if any((b - a < 4).any() for a, b in lev + [ad]): return 9., None
    R = E.eval_(lev, TG, ad); q = 0; w1 = s1 = 0
    for (c, on, st), (n, D, r) in R.items():
        if c == "CON_001": w1 += n; s1 += n * D[c]
        elif c == "CON_005": q += min(1., n / 60) * max(0, .985 - D[c]) * (1. if on != "droite" else .5)
        elif c == "ATTEXTE": q += .7 * max(0, .97 - D["CON_004"])
        else: q += min(1., n / 60) * (1 - D[c])
    return 1 - s1 / w1 + .5 * q, R
x = np.array([-50, 145, -53, 27, 185, -26, -21, 139, -69, 27, 170, -37, -28, 180, -24, -5, 190.5, -9], float); b, R = cout(x); t = time.time(); pas_ = np.array([4, 3, 4] * 6, float); n = 0
lim_lo = np.array([-52, 138, -76, 5, 165, -60] * 2 + [-30, 172, -27, -10, 187.5, -14], float); lim_hi = np.array([-20, 170, -45, 27, 189, -8] * 2 + [-22, 186, -20, -4, 192.5, -2.5], float)
while time.time() - t < 140:
    y = np.clip(x + al.normal(size=18) * pas_ * (al.random(18) < .25) * al.choice([.3, 1.]), lim_lo, lim_hi); c, r = cout(y); n += 1
    if c < b: x, b, R = y, c, r
print(n, "essais, cout %.3f" % b, x.round(1).tolist()); E.resume(R); print("  mots AT DISC :", [(k[1], k[2], round(v[1]["CON_004"], 2)) for k, v in R.items() if k[0] == "ATTEXTE"])
np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/brouillon/optim_prises.npy", x)
