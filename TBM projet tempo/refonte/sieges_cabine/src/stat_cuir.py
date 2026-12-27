# -*- coding: utf-8 -*-
"""Statistiques du relief, de la rugosite, de l'ombre et de la couleur dans les cartes, zone par zone (cuir du poste, cuir de la cabine)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy import ndimage as nd
def stat(nom, base, boite, k=1.0):
    A, N, C = (carte(base + q) for q in ("_ALBD.png", "_NORM.png", "_COMP.png")); x0, y0, x1, y1 = boite; f = lambda M: M[int(y0 * M.shape[0] / 4096):int(y1 * M.shape[0] / 4096), int(x0 * M.shape[1] / 4096):int(x1 * M.shape[1] / 4096)].astype(float)
    n = f(N) / 127.5 - 1; nz = np.maximum(n[..., 2], .05); s = np.stack([n[..., 0] / nz, n[..., 1] / nz], -1); h = s - nd.gaussian_filter(s, (6, 6, 0)); b = nd.gaussian_filter(s, (6, 6, 0)); c = f(C); a = f(A)
    q = lambda v: "%.0f/%.0f/%.0f" % tuple(np.percentile(v, (2, 50, 98)))
    print("%-34s pente fine eff. %.3f (%.1f deg)  pente large eff. %.3f (%.1f deg)  |  ombre %s  rugosite %s (moy %.2f, ecart %.3f)  metal %.0f | couleur moyenne %s ecart %.1f" % (nom, np.sqrt((h ** 2).sum(-1).mean()), np.degrees(np.arctan(np.sqrt((h ** 2).sum(-1).mean()))), np.sqrt((b ** 2).sum(-1).mean()), np.degrees(np.arctan(np.sqrt((b ** 2).sum(-1).mean()))), q(c[..., 0]), q(c[..., 1]), c[..., 1].mean() / 255, c[..., 1].std() / 255, c[..., 2].mean(), a.reshape(-1, 3).mean(0).round(0).astype(int), a.mean(-1).std()))
e = 4096 / 1100
z = lambda *b: tuple(v * e for v in b)
stat("poste : bourrelet assise", "CKP_SIEGES", z(110, 560, 400, 660)); stat("poste : flanc dossier (bas)", "CKP_SIEGES", z(160, 960, 400, 1050)); stat("poste : centre perfore", "CKP_SIEGES", z(650, 590, 750, 670)); stat("poste : centre dossier perfore", "CKP_SIEGES", z(500, 860, 780, 930)); stat("poste : appui-tete", "CKP_SIEGES", z(230, 260, 340, 380)); stat("poste : coque", "CKP_SIEGES", z(600, 700, 800, 780)); stat("poste : couture + points", "CKP_SIEGES", z(120, 662, 480, 684))
from cabine_morceaux import morceaux
V, U, N, c, ar, au, col, S = morceaux()
for nom, k in (("cabine : assise int. gauche", 264), ("cabine : dossier int. gauche", 267), ("cabine : assise arr. gauche", 247), ("cabine : moquette", 36), ("cabine : garniture haute", 7), ("cabine : paroi basse", 32)):
    u = U[c == k] * 4096; m = (u.min((0, 1)) + u.max((0, 1))) / 2; r = (u.max((0, 1)) - u.min((0, 1))) * .25; stat(nom + " (bloc)", "TBM960_CABINE", (*(m - r), *(m + r)))
