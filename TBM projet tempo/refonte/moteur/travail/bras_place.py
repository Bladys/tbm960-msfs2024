# -*- coding: utf-8 -*-
"""Le bras superieur deplace entre-t-il dans une autre piece ? Surfaces a moins du rayon (.605) de l'axe, place actuelle et place proposee, des deux cotes."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from bouts_outils import nuage
G = pickle.load(open(TR + "sources.pkl", "rb")); NOM = [n for n in G if not n.startswith(("TIGE", "TIRANT"))]
qui = {t["no"]: "%s:%d" % tuple(t["qui"][0][:2]) for n in NOM for t in G[n]["tubes"]}
def ax(c, neuf): a = np.array([c * 11.42, 6.86, -3.85 - 35.25]); b = np.array([c * (20.01 if neuf else 20.95), 10.30 if neuf else 10.40, -3.85 - 68.4]); return a, b
for c in (1, -1):
    R = {}
    for neuf in (0, 1):
        a, b = ax(c, neuf); L = np.linalg.norm(b - a); d = (b - a) / L
        for n in NOM:
            X, k = nuage(G[n]["tri"], .08); s = (X - a) @ d; e = np.linalg.norm(X - a - s[:, None] * d, axis=1); ok = (s > 3) & (s < L)
            t = np.asarray(G[n]["tid"])[k]; f = np.asarray(list(G[n]["fin"]), object)[k] if len(G[n]["fin"]) == len(G[n]["tri"]) else None
            for u in np.unique(t[ok & (e < .75)]):
                m = ok & (e < .75) & (t == u); i = np.flatnonzero(m)[np.argmin(e[m])]; R.setdefault((n, int(u)), {})[neuf] = (float(e[i]), -3.85 - X[i][2], -3.85 - X[m][:, 2].max(), -3.85 - X[m][:, 2].min())
    print("COTE", "GAUCHE" if c > 0 else "DROIT")
    for (n, u), v in sorted(R.items()):
        g = lambda k: "e %.2f a s %.1f (s %.1f a %.1f)" % v[k] if k in v else "loin"
        print("  %-22s %-30s actuel %-38s propose %s" % (n[:22], ("n%d %s" % (u, qui.get(u, ""))) if u >= 0 else "", g(0), g(1)))
