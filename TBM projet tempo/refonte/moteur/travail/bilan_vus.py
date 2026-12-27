# -*- coding: utf-8 -*-
"""Bilan : triangles jamais affiches, cout par piece, visibilite par tube (pixels cumules, gauche et droite)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle, glob
from vus import vues
S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); n = [len(s["V"]) for s in S]; deb = np.cumsum([0] + n); W = vues(); g = np.zeros(deb[-1], np.int64); d = g.copy(); nv = np.zeros(deb[-1], np.int32)
for i in range(60):
    z = np.load(TR + "vus_%02d.npz" % i); (g if W[i][0] > 0 else d)[z["k"]] += z["n"]; nv[z["k"]] += 1
np.savez(TR + "vus_tout.npz", g=g, d=d, nv=nv, deb=deb); print("== noeuds : triangles, jamais affiches en 60 vues")
for i, s in enumerate(S):
    if s["module"] in ("MOTEUR", "CAPOT"): a = nv[deb[i]:deb[i + 1]]; print("%-8s %-26s %-16s %6d  jamais vus %6d (%2.0f %%)" % (s["module"], s["noeud"], s["mat"][7:], n[i], (a == 0).sum(), 100 * (a == 0).mean()))
Z = pickle.load(open(TR + "rattache.pkl", "rb")); NOM = Z["nom"]; P = {}; Tb = {}; vu_ = {}
for i, s in enumerate(S):
    if s["module"] != "MOTEUR": continue
    j = vu_.get(s["noeud"], 0); vu_[s["noeud"]] = j + 1; r = Z["r"][s["noeud"]][j]; assert len(r["pc"]) == n[i]; a = slice(deb[i], deb[i + 1])
    for p in np.unique(r["pc"]):
        m = r["pc"] == p; q = P.setdefault((NOM[p] if p >= 0 else "(faite dans Blender) " + s["noeud"]), np.zeros(6)); q += [m.sum(), (m & (nv[a] == 0)).sum(), g[a][m].sum(), d[a][m].sum(), r["aire"][m].sum(), r["aire"][m & (nv[a] > 0)].sum()]
    for t in np.unique(r["tid"]):
        if t < 0: continue
        m = r["tid"] == t; q = Tb.setdefault(int(t), np.zeros(4)); q += [m.sum(), (m & (nv[a] == 0)).sum(), g[a][m].sum(), d[a][m].sum()]
puits = {}
for nd, l in Z["r"].items():
    if nd.startswith("MOTEUR_PUITS"):
        for r in l:
            for p in np.unique(r["pc"]): puits[NOM[p] if p >= 0 else "?"] = puits.get(NOM[p] if p >= 0 else "?", 0) + int((r["pc"] == p).sum())
pickle.dump(dict(pieces=P, tubes=Tb, puits=puits), open(TR + "bilan_vus.pkl", "wb"))
print("== pieces : triangles jeu / jamais vus / pixels gauche / pixels droite / aire in2 (vue) / copie puits")
for p, q in sorted(P.items(), key=lambda e: -e[1][0]): print("%-42s %6d  jamais %6d (%3.0f %%)  g %8d d %8d  aire %6.0f (%5.0f)  puits %5d" % (p, q[0], q[1], 100 * q[1] / q[0], q[2], q[3], q[4], q[5], puits.get(p, 0)))
print("total", sum(q[0] for q in P.values()), "jamais", sum(q[1] for q in P.values()))
