# -*- coding: utf-8 -*-
"""Triangles des cadres, des seuils et des baies autour des portes (tout ferme), par matiere."""
from rendu import *
S = charge(["FUSELAGE", "COCKPIT"], {})
B = {}
for s in S:
    V = s["V"]; B.setdefault(s["noeud"], []).append((s["mat"] if isinstance(s.get("mat"), str) else str(s.get("mat")), V))
def bte(*n):
    V = np.concatenate([v.reshape(-1, 3) for k in n for _, v in B[k]]); return V.min(0), V.max(0)
def compte(nom, lo, hi, noeuds=("FUSELAGE_MESH", "CABINE_MESH"), marge=.06, cond=None):
    lo, hi = np.array(lo) - marge, np.array(hi) + marge; tot = {}
    for n in noeuds:
        for m, V in B.get(n, []):
            c = V.mean(1); k = ((c > lo) & (c < hi)).all(1)
            if cond is not None: k &= cond(c)
            if k.any():
                A = np.linalg.norm(np.cross(V[k][:, 1] - V[k][:, 0], V[k][:, 2] - V[k][:, 0]), axis=1) / 2
                tot[(n, m)] = (int(k.sum()), round(float(A.sum()), 3))
    print(nom, "boite", lo.round(3), hi.round(3)); [print("    %-14s %-22s %6d t  %.3f m2" % (a, b, *v)) for (a, b), v in sorted(tot.items(), key=lambda t: -t[1][0])]
print(list(S[0].keys()))
compte("porte cabine", *bte("PORTE_CABINE_MESH"), marge=.07)
compte("porte pilote", *bte("PORTE_PILOTE_MESH"), marge=.07)
compte("coffre avant", *bte("PORTE_SOUTE_MESH"), marge=.08)
lo, hi = bte("PORTE_SOUTE_MESH"); compte("coffre avant, profondeur", (-.45, lo[1] - .1, lo[2]), (hi[0], hi[1], hi[2]), marge=.10)
compte("prise de parc", *bte("GPU_TRAPPE_MESH"), marge=.10)
