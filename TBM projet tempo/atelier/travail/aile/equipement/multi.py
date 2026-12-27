# -*- coding: utf-8 -*-
"""Résolution multi-vues des points de l'oreille, en coordonnées locales du radar (X bout d'aile, Y normale, Z vers le nez ; origine OR)."""
import io, contextlib
from calage6 import *
with contextlib.redirect_stdout(io.StringIO()): from local_eb import corrige
CA = {k: cam(k) for k in ("hegm", "eb554", "n694", "a980")}; LOC = lambda P: np.stack([(np.asarray(P) - OR) @ EX, (np.asarray(P) - OR) @ EY, (np.asarray(P) - OR) @ UR], -1); GLO = lambda L: OR + np.asarray(L)[..., 0:1] * EX + np.asarray(L)[..., 1:2] * EY + np.asarray(L)[..., 2:3] * UR
SG = dict(hegm=8.0, eb554=1.2, n694=1.0, a980=1.0)
ORK = dict(hegm=np.array([178.0086, -4.2608, -128.8821]))      # place du radome propre a la photo F-HEGM
def pix(k, L): L = np.asarray(L, float).copy(); L = L * np.array([-1, 1, 1]) if k == "a980" else L; return proj(CA[k], (GLO(L) + ORK.get(k, OR) - OR)[None])[0]
def resous(obs, L0=(5.5, 5, -4)):
    ob = {k: np.array(corrige(v) if k == "eb554" else v, float) for k, v in obs.items()}
    s = least_squares(lambda L: np.concatenate([(pix(k, L) - o) / SG[k] for k, o in ob.items()]), L0); return s.x, {k: (pix(k, s.x) - o).round(1).tolist() for k, o in ob.items()}
o2 = lambda x, y: (3300 + x / 2, 1200 + y / 2)
eb = lambda x, y: (1560 + x / 4.5, 1150 + y / 4.5)
def haut(P):
    v = np.linspace(-14, 9, 6001); S = PEAU.point(np.stack([np.full(len(v), -P[0]), v], 1)); k = np.argmin(np.hypot(S[:, 1] - P[1], S[:, 2] - P[2])); n = PEAU.normale(np.array([[-P[0], v[k]]]))[0]; return v[k], float((P - S[k]) @ n)
from cotes_aile import PEAU
if __name__ == "__main__":
    print("decalage : la peau de l'aile dans les photos n694/a980 est ~.7 in en avant du modele au bord arriere du boudin")
    T = {"coin arriere exterieur A (n694 2998,1984)": dict(hegm=o2(590, 150), eb554=eb(505, 170), n694=(2998, 1984), a980=(3295, 725)),
         "coin arriere exterieur A (n694 2990,1985)": dict(hegm=o2(590, 150), eb554=eb(505, 170), n694=(2990, 1985), a980=(3295, 725)),
         "coin arriere exterieur A (n694 3001,1962)": dict(hegm=o2(590, 150), eb554=eb(505, 170), n694=(3001, 1962), a980=(3295, 725)),
         "A sans n694": dict(hegm=o2(590, 150), eb554=eb(505, 170), a980=(3295, 725)),
         "coin bas B (n694 2977,2040)": dict(hegm=o2(240, 1040), eb554=eb(262, 360), n694=(2977, 2040), a980=(3331, 762)),
         "coin bas B (n694 2973,2042)": dict(hegm=o2(240, 1040), eb554=eb(262, 360), n694=(2973, 2042), a980=(3331, 762)),
         "B sans n694": dict(hegm=o2(240, 1040), eb554=eb(262, 360), a980=(3331, 762)),
         "coin arriere interieur C (n694 2976,1986)": dict(hegm=o2(265, 212), n694=(2976, 1986), a980=(3313, 715)),
         "C hegm a980": dict(hegm=o2(265, 212), a980=(3313, 715)), "C n694 a980": dict(n694=(2976, 1986), a980=(3313, 715)), "C eb(440,170) a980": dict(eb554=eb(440, 170), a980=(3313, 715)),
         "ligne fine haut": dict(n694=(2965, 1983), a980=(3319, 712)), "ligne fine bas": dict(a980=(3336, 740), n694=(2962, 2000)), "pli bas D": dict(eb554=eb(275, 285), a980=(3337, 757))}
    for n, o in T.items(): L, r = resous(o); P = GLO(L); print("%-44s local X %.2f Y %.2f Z %.2f | H (%.2f %.2f %.2f) hauteur %.2f |" % (n, *L, *P, haut(P)[1]), r)
