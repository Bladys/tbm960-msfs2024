# -*- coding: utf-8 -*-
"""recalage de la camera de t980_pilote_z avec, en plus des points communs, la ligne noire du bord de la glace et des bornes physiques : la silhouette de la garniture reste dans la baie."""
import types, sys
src = open("faisceau.py", encoding="utf8").read().split("X0 = []")[0]; exec(src)
from relief_test import REL, au, K as KK, V0, T as TT, TOUR
v0 = np.load("faisceau.npy"); R = res(v0, True); X = v0[11:].reshape(-1, 3)
print("avant :"); 
for i, n in enumerate(NOMS): print("  %-10s %s d %5.2f residus %s" % (n, X[i].round(2), REL(X[i:i + 1])[2][0], R[n].round(2)))
KV = F.dans(KK, "vitre_pilote", -.20); KV = TT.serre(KV, .3, .3)
VIT = (np.array([(650, 335), (700, 440), (760, 555), (820, 675), (880, 795), (940, 910), (1000, 1025), (1040, 1090)], float) / 2.2 + (20, 10))
SIL = np.array([(520, 85), (600, 82), (700, 95), (800, 118), (870, 145), (905, 185), (930, 240), (965, 370), (1000, 460), (1050, 580), (1100, 700), (1150, 830), (1190, 940)], float) / 2.2 + (20, 10)
SIB = np.array([(1372, 400), (1385, 640), (1390, 860), (1387, 1060), (1360, 1320), (1330, 1355), (1250, 1345), (1130, 1310)], float) / 2.4 + (40, 560)
S_ = np.arange(0, TOUR, .5); 
def grille(e, d): return KK.point(au(S_, e)[0], d)
G = {(e, d): grille(e, d) for e in (-.55, -.9, -1.4) for d in (-2.0, -2.6, -3.2, -3.8, -4.4, -5.0, -5.6)}
def bornes(p):
    """de combien (pouces image) chaque pixel de silhouette sort de l'enveloppe des lignes e = -.55, profondeur 2 a limite"""
    out = []
    for px, lim in [(q, 3.5) for q in SIL] + [(q, 5.7) for q in SIB]:
        best = 1e9
        for (e, d), P in G.items():
            if -d > lim or e != -.55: continue
            Q = cam(p, P); best = min(best, np.linalg.norm(Q - px, axis=1).min())
        out.append(best)
    return np.array(out) / 28
def res2(v):
    p = v[:9]; r = list(res(v)); r += list(dpoly(VIT, cam(p, KK.point(KV, -.33))) / 28 / .12)
    # la silhouette exterieure de la bande (e = -.55, d de -2 a lim) doit atteindre les pixels de silhouette : ecart signe le long de la normale
    r += list(bornes(p) / .20); return np.array(r)
if __name__ == "__main__":
    print("bornes avant", bornes(v0[:9]).round(2), "vitre", (dpoly(VIT, cam(v0[:9], KK.point(KV, -.33))) / 28).round(2))
    best = None
    for k in (1.0, .8, .65):
        v = v0.copy(); c = np.array([24., 8., -131.]); v[3:6] = c + (v[3:6] - c) * k; v[6] *= k
        s = least_squares(res2, v, loss="soft_l1", x_scale=np.r_[np.full(3, .01), np.full(3, 2.), 100, 30, 30, .3, .3, np.full(v0.size - 11, .3)], max_nfev=60); print(k, "cout", round(s.cost, 2), s.x[:11].round(3))
        if best is None or s.cost < best.cost: best = s
    np.save("faisceau2.npy", best.x); v = best.x; R = res(v, True); X = v[11:].reshape(-1, 3); print("bornes", bornes(v[:9]).round(2)); print("vitre", (dpoly(VIT, cam(v[:9], KK.point(KV, -.33))) / 28).round(2), "lisiere", (dpoly(LIP, cam(v[:9], PL)) / 28).round(2))
    for i, n in enumerate(NOMS): q = REL(X[i:i + 1]); print("  %-10s %s d %5.2f e %5.2f residus %s" % (n, X[i].round(2), q[2][0], q[3][0], R[n].round(2)))
