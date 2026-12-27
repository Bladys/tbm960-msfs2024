import csv, numpy as np
D = "enregistreur/essais_jeu/moteur_Rays_TBM_960_Complet_%s.csv"; ESS = [("034951", 2300., 1.), ("035604", 11855., .1918), ("041855", 1954., 1.4)]
def lire(f):
    L = [l for l in open(D % f, encoding="utf-8-sig") if not l.startswith("#")]; P, der = [], None
    for r in csv.DictReader(L):
        if r["phase"] != der: P.append([r["phase"], []]); der = r["phase"]
        P[-1][1].append([float(r[k]) for k in ("t", "itt", "ng", "debit", "couple", "np")])
    return [(n, np.array(v)) for n, v in P]
T = [lire(e[0]) for e in ESS]; print([len(t) for t in T])
for k, (n, a) in enumerate(T[0]):
    if not n.startswith(("manette 40", "manette 100", "plein gaz", "manette 20", "reduit")): continue
    v = [t[k][1] for t in T]; d = min(x[-1, 0] - x[0, 0] for x in v)
    if d < 3: continue
    X = np.arange(0, d, .8); X = np.append(X, d); f = lambda m, c: np.interp(X, m[:, 0] - m[0, 0], m[:, c]); x = [(f(m, 1) + 273.15) * 1.8 / e[2] for m, e in zip(v, ESS)]
    g = (x[1] - x[0]) / (ESS[1][1] - ESS[0][1]); c = ESS[0][1] * g - x[0]; pred = (ESS[2][1] * g - c) * ESS[2][2] / 1.8 - 273.15; vrai = f(v[2], 1)
    print("== " + n)
    for i in range(len(X)): print("  %5.2f s  ng %5.1f debit %4.0f | g %.4f  c %6.1f | K10 calcule %6.1f lu %6.1f" % (X[i], f(v[0], 2)[i], f(v[0], 3)[i], g[i], c[i], pred[i], vrai[i]))
