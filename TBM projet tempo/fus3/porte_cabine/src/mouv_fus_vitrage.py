# -*- coding: utf-8 -*-
"""Mouvement de l'issue de secours (cote droit). Manuel : retirer le cache, tirer la poignee, tirer le panneau vers soi de haut en bas, puis le sortir de son logement.
  poignee (0 a 1) : le cache pivote autour de son bord bas ; la plaque interieure est tiree, ses griffes rentrent ; la languette exterieure, liee au meme axe, se souleve.
  bascule (0 a 1) : le panneau tourne de 15 deg vers l'interieur autour de la ligne de ses pieds. Son bord haut glisse alors vers le toit : presque pas de levee avant 5 deg, puis .9 in.
  sortie  (0 a 1) : le siege de droite deborde de 5 in devant l'ouverture : le panneau ne peut pas venir droit vers l'allee. Son bord arriere entre le premier (lacet autour du bord avant bas),
                    il recule le long de la paroi pour degager le siege, puis entre dans l'allee en finissant de basculer. Cles cherchees par calcul entre les pieces de `cabine` : jeu de .18 in
                    au depart, dans le cadre, puis .3 in au moins.
numpy seul."""
import numpy as np
import cotes_fuselage as F

PIVOT = np.array([-24.6, 6.40, -182.9]); AXE = np.array([0.0, .0225, 1.0])                 # ligne des pieds, parallele au bord bas de l'ouverture
BASCULE = 15.0; LEVEE = ((0, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15), (0, 0, .05, .10, .13, .18, .25, .40, .55, .75, .92))      # degres -> pouces
COIN = np.array([-21.3, 0.0, -172.47])                                                     # bord avant bas du panneau, axe vertical du lacet
#          avancement ; x, y, a (pouces) ; lacet, bascule (degres)
SORTIE = np.array([(0.0, 0.0, .92, 0.0, 0.0, 15.0), (.14, .295, 1.741, -.27, -7.9, 15.5), (.28, -.346, 1.714, -1.15, -9.5, 16.2), (.40, -.334, 1.60, -2.63, -12.8, 16.8), (.52, 1.439, 1.735, -4.55, -16.7, 18.1), (.66, 5.993, 1.848, -6.71, -20.7, 21.1), (1.0, 12.0, 2.0, -9.0, -25.0, 25.0)])
POIGNEE = (np.array([-15.847, 29.759, -184.339]), np.array([-15.920, 29.797, -181.340])); TIRE = 50.0                                                      # axes sur le panneau ferme ; angles [E]
CACHE = (np.array([-18.438, 26.059, -185.741]), np.array([-18.532, 26.126, -179.945])); RABAT = -155.0
VOLET = (np.array([-17.669, 30.72, -184.499]), np.array([-17.747, 30.761, -181.299])); LEVE = -38.0
GROUPES = {"ISSUE": dict(anim="issue", parent="FUSELAGE", origine=tuple(PIVOT))}
GROUPES.update({n: dict(anim="issue", parent="ISSUE", origine=tuple((a + b) / 2)) for n, (a, b) in (("ISSUE_CACHE", CACHE), ("ISSUE_POIGNEE_INT", POIGNEE), ("ISSUE_POIGNEE_EXT", VOLET))})


def part(k, a, b):
    """avancement propre d'une phase entre a et b de l'etape."""
    return F.doux((k - a) / (b - a))


def glisse(v):
    M = np.eye(4); M[:3, 3] = v; return M


def cles(T, x):
    """interpolation cubique monotone des lignes de T, premiere colonne = abscisse."""
    X, Y = T[:, 0], T[:, 1:]; h = np.diff(X); d = np.diff(Y, axis=0) / h[:, None]; m = np.zeros_like(Y); a, b = d[:-1], d[1:]; w1, w2 = (2 * h[1:] + h[:-1])[:, None], (h[1:] + 2 * h[:-1])[:, None]; g = a * b > 0
    m[1:-1] = np.where(g, (w1 + w2) / (w1 / np.where(g, a, 1) + w2 / np.where(g, b, 1)), 0); m[0], m[-1] = d[0], d[-1]; i = int(np.clip(np.searchsorted(X, x, side="right") - 1, 0, len(h) - 1)); t = (x - X[i]) / h[i]
    return Y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i] * t * t * (t - 1)


def panneau(x, y, a, lacet, bascule):
    """matrice du panneau : bascule autour des pieds, lacet autour du bord avant, puis deplacement."""
    return glisse(np.array([x, y, a])) @ F.matrice(COIN, COIN + np.array([0, 1.0, 0]), lacet) @ F.matrice(PIVOT, PIVOT + AXE, -bascule)


def pose(M, e):
    c = F.chrono("issue", e["issue"]); k = min(max(e["issue"] / F.ETAPES["issue"]["poignee"][1], 0.0), 1.0); t = BASCULE * c["bascule"]; s = c["sortie"]
    P = panneau(*cles(SORTIE, s)) if s > 0 else panneau(0, np.interp(t, *LEVEE), 0, 0, t); R = {"ISSUE": P}
    R["ISSUE_CACHE"] = P @ F.matrice(*CACHE, RABAT * part(k, 0, .55)); R["ISSUE_POIGNEE_INT"] = P @ F.matrice(*POIGNEE, TIRE * part(k, .45, 1)); R["ISSUE_POIGNEE_EXT"] = P @ F.matrice(*VOLET, LEVE * part(k, .45, 1)); return R
