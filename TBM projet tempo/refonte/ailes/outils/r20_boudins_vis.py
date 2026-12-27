# -*- coding: utf-8 -*-
"""boudins : les tubes gonflables se devinent dans le reflet, en envergure (F-HAHF a EBACE, boudin exterieur au soleil) ; vis du bout d'aile brun bronze (N960DH, F-HAHF : tetes sombres et brunes, pas gris clair)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/famille.py", textes=[
('    "meche_noire": ((.0140, .0140, .0145), .60, 0, .10, .05,', '    "vis_bronze": ((.172, .124, .088), .31, 1, .08, .07, ((.42, .34, .26), .35), .20, "vis du bout d\'aile, acier au film bronze"),      # [M] N960DH, F-HAHF, N961PG : tetes et rondelles brun sombre, 5 fois plus sombres que la peinture blanche\n    "meche_noire": ((.0140, .0140, .0145), .60, 0, .10, .05,'),
('"lentille_phare": .01, "meche_noire": .008,', '"lentille_phare": .01, "vis_bronze": .010, "meche_noire": .008,'),
], essai=essai)
change(R + "/aile/pieces_aile_saumon.py", textes=[
('affleurante et sa vis cruciforme, acier brun sombre [M] N2PD, N960DH ; k : echelle"""', 'affleurante et sa vis cruciforme, brun bronze [M] N2PD, N960DH, F-HAHF ; k : echelle"""'),
('(.0115, .182 * k)], n, "acier_sombre"); r.sens = True; return r + RB.tete_croix(.36 * k, "acier_sombre", .0175, m, -.006)', '(.0115, .182 * k)], n, "vis_bronze"); r.sens = True; return r + RB.tete_croix(.36 * k, "vis_bronze", .0175, m, -.006)'),
], essai=essai)
change(R + "/aile/patine_aile.py", apres={"ATLAS_W": '''

def RELIEF_W(F):
    """boudins de degivrage : les tubes gonflables, couches en envergure, se devinent dans le reflet [M] F-HAHF (EBACE, boudin exterieur gauche au soleil : cinq a six traits paralleles au bord d'attaque). Pas 1,2 in, creux .08 mm [E]. Rien dans la couleur : le caoutchouc reste noir uni."""
    m = F.est("degivreur"); h = np.zeros(m.shape, np.float32)
    if not m.any(): return h
    X, V, PAS = np.arange(29.0, 233.0, 1.5), np.arange(-7.0, 4.51, .05), 1.2; C = G.PEAU.point(np.stack([-np.repeat(X, len(V)), np.tile(V, len(X))], 1)).reshape(len(X), len(V), 3); P = np.asarray(F.P[m], float); e = np.array([.3, 1, 1.0])
    j = cKDTree((C * e).reshape(-1, 3)).query(P * e, workers=-1)[1] % len(V); i = (P[:, 0] - X[0]) / 1.5; v = j.astype(float); lit = lambda w: np.stack([ND.map_coordinates(C[..., k], [i, w], order=1, mode="nearest") for k in range(3)], 1)
    for _ in range(3): t = lit(v + .5) - lit(v - .5); v = np.clip(v + ((P - lit(v)) * t).sum(1) / np.maximum((t * t).sum(1), 1e-9), 0, len(V) - 1)
    v = V[0] + .05 * v; x = P[:, 0]; bord = lambda f, face: np.interp(x, X, G.uv(X, f(X), face)[:, 1]); d = np.minimum(v - bord(G.BOUDIN_H, "h"), bord(G.BOUDIN_B, "b") - v)
    s = (v + .03 * bruit3(F.P[m], (26, 60, 60), 2, 419)) / PAS + .5; g = np.abs(s - np.round(s)) * PAS; w = max(.13, 1.7 * F.px); force = np.clip(1 + .30 * bruit3(F.P[m], (17, 2, 2), 2, 420), .35, 1.7)
    h[m] = marche(d, .60, 1.05) * force * (-.0032 * (.13 / w) * np.exp(-(g / w) ** 2))      # rien sur la bandelette des vis
    q = ND.binary_dilation(m, iterations=3) & F.vide; ii = ND.distance_transform_edt(~m, return_distances=False, return_indices=True); h[q] = h[ii[0][q], ii[1][q]]; return h      # trois pixels de marge : pas de fausse pente au bord de l'ilot'''}, textes=[
('import numpy as np\nfrom patine import *\n', 'import numpy as np\nfrom scipy.spatial import cKDTree\nfrom patine import *\n'),
], essai=essai)
