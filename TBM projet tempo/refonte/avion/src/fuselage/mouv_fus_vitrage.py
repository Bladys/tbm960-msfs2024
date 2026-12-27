# -*- coding: utf-8 -*-
"""Mouvement de l'issue de secours (cote droit). Manuel : retirer le cache, tirer la poignee, tirer le panneau vers soi de haut en bas, puis le sortir de son logement.
  poignee (0 a 1) : le cache pivote autour de son bord bas ; la plaque interieure est tiree, ses griffes rentrent ; la languette exterieure, liee au meme axe, se souleve.
  bascule (0 a 1) : le panneau tourne de 11 deg vers l'interieur autour de la ligne de ses pieds. Son bord haut glisse alors vers le toit : .10 in de levee a 7 deg, puis .65 in.
  sortie  (0 a 1) : le siege de droite deborde de 5 in devant l'ouverture : le panneau ne peut pas venir droit vers l'allee. Son bord arriere entre le premier (lacet autour du bord avant bas),
                    il recule de 8 in le long de la paroi pour degager le dossier, puis continue de basculer, haut vers l'allee, et se couche en travers des deux sieges avant [O] "put the emergency exit door inside fuselage" ;
                    la pose finale est un equilibre calcule : quatre appuis sur les deux assises, centre de gravite au-dessus de l'allee. Cles cherchees par calcul entre les pieces de `cabine`, tablette a 10,2 in :
                    jeu entre les maillages, controle tous les centiemes de course : .02 a .10 in tant que le panneau coulisse dans son cadre, puis .18 in et plus jusqu'aux assises ; le joint de caoutchouc frole le bord de la garniture fixe a issue = .336.
numpy seul."""
import numpy as np
import cotes_fuselage as F

PIVOT = np.array([-24.6, 6.40, -182.9]); AXE = np.array([0.0, .0225, 1.0])                 # ligne des pieds, parallele au bord bas de l'ouverture
BASCULE = 11.0; LEVEE = ((0, 4, 5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 10, 11), (0, .04, .05, .06, .07, .10, .15, .20, .30, .45, .57, .65))      # degres -> pouces
COIN = np.array([-21.3, 0.0, -172.47])                                                     # bord avant bas du panneau, axe vertical du lacet
TRAVERS = np.array([0.0, 6.4, -182.9])                                                     # axe transversal de l'assiette : positif, bord avant vers le bas
#          avancement ; x, y, a (pouces) ; lacet, bascule, assiette (degres). Derniere ligne : pose sur les assises
SORTIE = np.array([(0.0, 0.0, .65, 0.0, 0.0, 11.0, 0.0), (.08, -.37, .88, -.17, -9.7, 14.3, 1.8), (.16, -.70, .96, -1.05, -15.1, 16.2, 1.2), (.24, -.88, 1.13, -2.24, -18.8, 17.0, .1), (.32, -.29, 1.25, -3.26, -22.0, 18.1, -.7), (.40, 1.04, 1.38, -4.07, -24.1, 19.6, -.4),
                   (.52, 3.46, .98, -5.26, -25.0, 23.6, .6), (.68, 6.27, -.29, -7.15, -19.9, 32.5, 2.3), (.84, 8.77, -2.81, -8.25, -10.1, 48.1, 5.1), (1.0, 10.92, -6.40, -7.79, 0.0, 72.43, 8.43)])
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


def panneau(x, y, a, lacet, bascule, assiette=0.0):
    """matrice du panneau : bascule autour des pieds, lacet autour du bord avant, assiette autour d'un axe transversal, puis deplacement."""
    return glisse(np.array([x, y, a])) @ F.matrice(TRAVERS, TRAVERS + np.array([1.0, 0, 0]), assiette) @ F.matrice(COIN, COIN + np.array([0, 1.0, 0]), lacet) @ F.matrice(PIVOT, PIVOT + AXE, -bascule)


# Les assises refaites sont plus hautes que celles pour lesquelles SORTIE a ete cherchee : la fin de course est relevee et couchee sur elles (porte6/pose_issue.py : equilibre, quatre appuis, 1 mm de jeu).
REPOSE = dict(debut=.68, tourne=np.array([-12.665, .075, .883]), leve=np.array([0.0, 3.263, 0.0]), centre=np.array([.309, 1.162, -189.968]))

# retouche en chemin (issue ; x vers la gauche, y vers le haut, en mm) : le bord haut passe sous la garniture du plafond, puis le pied passe au-dessus de la tablette de paroi (porte6/cherche_issue.py, essai « g »)
RETOUCHE = np.array([(0, 0, 0), (.30, 0, 0), (.32, 0, -5), (.35, 0, -5), (.38, 0, -3), (.42, 0, -1), (.46, 4, 0), (.50, 8, 4), (.54, 14, 14), (.58, 20, 26), (.60, 22, 30), (.62, 22, 32), (.66, 14, 24), (.70, 4, 10), (.76, 0, 0), (1, 0, 0)], float)


def repose(P, t):
    """releve le panneau P (issue = t) vers sa pose sur les assises : rotation autour de son centre, puis levee, en douceur de debut a 1."""
    w = F.doux((t - REPOSE["debut"]) / (1 - REPOSE["debut"]))
    d = np.r_[cles(RETOUCHE, t), 0.0] / 25.4; P = glisse(d) @ P
    if w == 0: return P
    c = (P @ np.linalg.inv(panneau(*SORTIE[-1, 1:])) @ np.r_[REPOSE["centre"], 1.0])[:3]; v = np.radians(REPOSE["tourne"]) * w; n = np.linalg.norm(v)
    return glisse(REPOSE["leve"] * w) @ F.matrice(c, c + v / n, np.degrees(n)) @ P


def pose(M, e):
    c = F.chrono("issue", e["issue"]); k = min(max(e["issue"] / F.ETAPES["issue"]["poignee"][1], 0.0), 1.0); t = BASCULE * c["bascule"]; s = c["sortie"]
    P = panneau(*cles(SORTIE, s)) if s > 0 else panneau(0, np.interp(t, *LEVEE), 0, 0, t); P = repose(P, e["issue"]); R = {"ISSUE": P}
    R["ISSUE_CACHE"] = P @ F.matrice(*CACHE, RABAT * part(k, 0, .55)); R["ISSUE_POIGNEE_INT"] = P @ F.matrice(*POIGNEE, TIRE * part(k, .45, 1)); R["ISSUE_POIGNEE_EXT"] = P @ F.matrice(*VOLET, LEVE * part(k, .45, 1)); return R
