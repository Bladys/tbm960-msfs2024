# -*- coding: utf-8 -*-
"""Decoration calculee, superposee aux photos calees : lignes de decoration.py posees sur la surface S."""
import sys, numpy as np; sys.path.insert(0, "."); sys.path.insert(0, "../src")
from calque import calque; import surface_fuselage as S, decoration as D
def flanc(P, cote, rang=0):
    P = np.asarray(P, float); v = np.linspace(P[:, rang].min(), P[:, rang].max(), 90); w = D._interp(P, v, rang); a, y = (v, w) if rang == 0 else (w, v); return S.flanc(y, a, cote, 0.0)
def ferme(P, cote): Q = D._lisse(P); Q = np.vstack([Q, Q[:1]]); return S.flanc(Q[:, 1], Q[:, 0], cote, 0.0)
def plan(P, x): Q = D._lisse(P); Q = np.vstack([Q, Q[:1]]); return np.stack([np.full(len(Q), x), Q[:, 1], Q[:, 0]], 1)
def tout(c):
    L = [(flanc(P, c), k) for P, k in ((D.BANDE_HAUT, "#00ff00"), (D.BANDE_BAS, "#00ff00"), (D.NOIR_AR, "#00ffff"), (D.ROUGE_AR, "#ffff00"), (D.FILET2, "#ff00ff"), (D.DIAG_HAUT, "#ff8000"))] + [(flanc([q for q in P if q[0] > -24 and q[0] < 31], c, 0), k) for P, k in ()]
    L += [(flanc(P, c, 0) if False else S.flanc(np.linspace(max(-23, min(q[0] for q in P)), min(31, max(q[0] for q in P)), 60), D._interp(P, np.linspace(max(-23, min(q[0] for q in P)), min(31, max(q[0] for q in P)), 60)), c, 0.0), "#ff8000") for P in (D.ESSE_AV, D.ESSE_AR, D.DIAG_BAS)]
    L += [(ferme(D.FAUCILLE, c), "#00ff00"), (ferme(D.TRAIT, c), "#00ff00")]; x = 1.0 * c; L += [(plan(P, x * e), "#00ff00") for P, e in ((D.FLAMME, 3.0), (D.CLAIR, 2.6), (D.RUBAN, 1.6), (D.VOILE, 1.6))]; return L
for ph, c, cadre in (("fhahf554", 1, (900, 360, 2600, 960)), ("n330kt", 1, (2300, 1650, 3300, 900)), ("n961pg", -1, (1300, 1500, 3300, 900))): calque(ph, tout(c), cadre, "vues/deco_%s.jpg" % ph, taille=1900, gamma=1.2, ep=1)
