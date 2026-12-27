"""discontinuites d'eclairage sur la paroi de l'embrasure, et ecart du maillage a la surface voulue"""
from pts25 import *
z = np.load("nrm.npz"); V, N, F_ = z["V"], z["N"].reshape(-1, 3, 3), z["F"]; G = V[F_].mean(1); rv, rg = REL(V), REL(G); pv, pg = Q.paroi(rv), Q.paroi(rg); fg, fv = Q.f_haut(G), Q.f_haut(V)
print("sommets : |f| max", np.abs(fv).max().round(3), " centres : f min max", fg.min().round(3), fg.max().round(3))
i = np.argsort(-np.abs(fg))[:25]
for k in i: print("face", k, "centre", G[k].round(2), "f %.3f" % fg[k], "paroi %.3f" % pg[k], "d %.2f w %.2f" % (rg[2, k], rg[4, k]), "sommets f", fv[F_[k]].round(3), "cotes", np.linalg.norm(V[F_[k]] - V[np.roll(F_[k], 1)], axis=1).round(2))
E = {}; L = []
for f, t in enumerate(F_.tolist()):
    for k in range(3):
        a, b = t[k], t[(k + 1) % 3]; c = (min(a, b), max(a, b)); n = {a: N[f, k], b: N[f, (k + 1) % 3]}
        if c in E:
            g, m = E[c]
            if abs(pg[f]) < .12 and abs(pg[g]) < .12 and rg[2, f] < rg[12, f] - .02 and rg[2, g] < rg[12, g] - .02:
                an = max(np.degrees(np.arccos(np.clip(n[v] @ m[v], -1, 1))) for v in c)
                if an > .6: L.append((an, c, f, g))
        else: E[c] = (f, n)
L.sort(key=lambda x: -x[0]); print("aretes brisees sur la paroi :", len(L))
for an, c, f, g in L[:40]:
    m = V[list(c)].mean(0); r = REL(m[None])[:, 0]; print("angle %5.1f milieu %s d %.2f w %.2f long %.2f  paroi des sommets %s  des centres %.3f %.3f  z %.2f" % (an, m.round(2), r[2], r[4], np.linalg.norm(V[c[0]] - V[c[1]]), pv[list(c)].round(3), pg[f], pg[g], 0))
print("---- brisures douces")
L = [x for x in L if x[0] < 70]
for an, c, f, g in L[:60]:
    m = V[list(c)].mean(0); r = REL(m[None])[:, 0]; print("angle %5.1f milieu %s d %.2f w %.2f long %.2f  paroi des sommets %s  des centres %.3f %.3f f %.3f %.3f" % (an, m.round(2), r[2], r[4], np.linalg.norm(V[c[0]] - V[c[1]]), pv[list(c)].round(3), pg[f], pg[g], fg[f], fg[g]))
print("---- pres de la vis du haut")
k = np.nonzero(np.linalg.norm(G - [20.45, 25.0, -135.5], axis=1) < .9)[0]
for i in k: print("face", i, "centre", G[i].round(2), "f %.3f paroi %.3f" % (fg[i], pg[i]), "sommets", V[F_[i]].round(2).tolist(), "f", fv[F_[i]].round(3), "paroi", pv[F_[i]].round(3))
