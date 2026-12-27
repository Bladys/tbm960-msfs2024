# -*- coding: utf-8 -*-
"""Mouvements du module « cable » du groupe de parc : câble rangé (suit le chariot), câble branché posé au sol, fiche, câble souple à plusieurs os. numpy seul, sans Blender.

Les formes viennent d'un calcul d'équilibre fait une fois pour toutes : tige élastique inextensible, avec son poids, le sol, le frottement, et la fiche tenue à la main (programme d'essai travail/gpu/cable/trace.py).
Elles sont rangées ici en tables, en centièmes de pouce. Repos (cable = 0) : fiche posée au sol, câble à plat ; ces pièces sont alors cachées.

Repères utiles aux voisins, en pouces, repère du chariot :
  R_BRIN : rayon d'un brin gainé ; SORTIES : axes des deux brins à la bouche ; DIR_SORTIE : direction de sortie (vers l'avant et le bas) ; CROCHETS : les deux crochets à col de cygne de la façade ; leurs barres passent sous le bord de la poche pour que le câble rangé ne cache pas les commandes.
Les crochets pivotent sur leur col : ouverts vers l'avant pour porter le câble rangé, ils se rabattent contre la façade, vers l'extérieur, dès que le câble est déroulé (cable de 0 à 0,06)."""
import numpy as np
import cotes_gpu as G

R_BRIN = 23.0 / G.IN                                                             # câble 4/0 sous une grosse gaine tressée : 46 mm hors tout ; la planche A montre 48 à 50 mm [E]
ECART = .834                                                                     # demi-écart des deux brins liés : ils se touchent
_b = G.SORTIE_CABLE["bouche"]; SORTIES = [G.pt(_b[2], _b[1], _b[0] + d) for d in (-34.0, 34.0)]; BOUCHE = G.pt(_b[2], _b[1], _b[0]); DIR_SORTIE = np.array([0, -.72, .69]) / np.hypot(.72, .69)      # brin A (négatif) à droite du chariot, brin B (positif) à gauche
CROCHETS = dict(lat=(-172.5, 172.5), y=(903.0, 933.0), l=50.0, col=27.0, axe=838.0, d=14.0, bout=187.0, canon=(905.0, 931.0), rabat=90.0)      # milieu en lat (entre la platine de sortie et la poignée), bas et haut de la platine (mm VRAIS, après réduction), largeur ; distance du col à la façade, hauteur, diamètre et bout de la barre ; bas et haut du canon où tourne le col ; angle de rabattement [E]


def pivot(k): q = CROCHETS; return tuple(tuple(float(c) / G.IN for c in (q["lat"][k], y, q["col"])) for y in q["canon"])      # axe du crochet k (0 : droite du chariot, 1 : gauche), de bas en haut


# ================================================================== fiche MS25488
LF = 9.4                                                                         # face avant -> sortie des serre-câbles, en pouces (238,8 mm ; norme : 184 à 241 mm)
ENFONCEE = -1.60                                                                 # face avant de la fiche en fin de course, sur l'axe sortant ; 0 = embouchure du blindage (le blindage du modèle de l'avion a 1,625 in de fond)
D_BROCHES, D_PRESENTEE = ENFONCEE + G.COURSE_FICHE, 6.5                          # début de la course droite sur les broches (cable = 0,8), fiche présentée dans l'axe (0,55)
MAIN = 4.6                                                                       # point du corps tenu à la main, depuis la face avant
Z = np.asarray(G.Z_PRISE, float); X_PRISE = np.array([.795, .600, -.086]); X_PRISE = X_PRISE - (X_PRISE @ Z) * Z; X_PRISE /= np.linalg.norm(X_PRISE)      # vers la grosse broche négative ; la petite broche est du côté opposé
R_PRISE = np.stack([X_PRISE, np.cross(Z, X_PRISE), Z], 1)
SORTIE_SOL, CAP_SOL = np.array([@E0@]), np.array([@TE@])      # fiche au sol : sortie des serre-câbles, direction du nez
R_SOL = np.stack([np.cross(CAP_SOL, [0, 1, 0]), np.cross(-CAP_SOL, np.cross(CAP_SOL, [0, 1, 0])), -CAP_SOL], 1)


def _quat(R):
    q = np.empty(4); t = np.trace(R); i = int(np.argmax([t, R[0, 0], R[1, 1], R[2, 2]]))
    if i == 0: q[:] = 1 + t, R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]
    else: a = i - 1; b, c = (a + 1) % 3, (a + 2) % 3; q[0] = R[c, b] - R[b, c]; q[1 + a] = 1 + R[a, a] - R[b, b] - R[c, c]; q[1 + b] = R[b, a] + R[a, b]; q[1 + c] = R[c, a] + R[a, c]
    return q / np.linalg.norm(q)


def _mat(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def _hermite(t, p0, p1, m0, m1): return (2 * t ** 3 - 3 * t * t + 1) * p0 + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * p1 + (t ** 3 - t * t) * m1


_q0, _q1 = _quat(R_SOL), _quat(R_PRISE); _q1 = _q1 if _q0 @ _q1 > 0 else -_q1; _o = float(np.arccos(min(1.0, _q0 @ _q1)))


def distance(v):
    """de la face avant de la fiche à l'embouchure de la prise, sur l'axe, quand cable va de 0,55 à 1"""
    return _hermite((v - .55) / .25, D_PRESENTEE, D_BROCHES, -6.5, -3.75) if v <= .8 else _hermite((v - .8) / .2, D_BROCHES, ENFONCEE, -3.0, 0.0)


def fiche(v):
    """matrice de la fiche : origine au centre de la face avant, X vers la douille négative, Y épaisseur, Z vers le câble. Elle se lève (0 à 0,55), approche dans l'axe (0,55 à 0,8), glisse droit sur les broches (0,8 à 1)."""
    k = G.lisse(v, .06, .52); R = _mat(np.sin((1 - k) * _o) / np.sin(_o) * _q0 + np.sin(k * _o) / np.sin(_o) * _q1)
    if v >= .55: C = G.PRISE + (distance(min(v, 1.0)) + MAIN) * Z
    else: t = max(v, 0.0) / .55; C = _hermite(t, SORTIE_SOL - (LF - MAIN) * R_SOL[:, 2], G.PRISE + (D_PRESENTEE + MAIN) * Z, 0 * Z, -14.3 * Z) + np.array([2.5, 4.2, -1.0]) * np.sin(np.pi * t) ** 2 * (1 - .45 * t)
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = C - MAIN * R[:, 2]; return M


FICHE_SOL = fiche(0.0); _FS = np.linalg.inv(FICHE_SOL)

# ================================================================== tables : axe de la paire de brins (x, y, a) en centièmes de pouce
def _t(s, *forme): return np.array(s.split(), float).reshape(forme) / 100


FIXE = _t("""@FIXE@""", -1, 3)      # partie fixe, de la bouche à la jonction, un point tous les PAS pouces
RANGE = _t("""@RANGE@""", -1, 3)      # câble rangé : de la bouche à la fiche, un point tous les 2 pouces ; trois passages sur les crochets
FORMES = _t("""@FORMES@""", @NV@, @NOS@, 3)      # partie souple, deux derniers mètres : position des @NOS@ os pour cable = 0, 0,04, ... 1
TORSION = np.radians(_t("""@TORSION@""", @NV@, @NOS@) * 10)      # la paire de brins est à plat au sol et tourne d'un quart de tour avant la fiche
NV, NOS = FORMES.shape[:2]; S_OS = np.array([@SOS@]); PAS = @PAS@; T_JONCTION = np.array([@TJ@]); L_SOL = PAS * (len(FIXE) - 1) + S_OS[-1]      # abscisses des os depuis la jonction (serrés là où le câble se plie) ; pas de la table FIXE ; longueur de la bouche à la fiche


# ================================================================== courbes et repères
def pentes(P, s, a, b):
    """dérivées (par pouce) d'une courbe à courbure continue passant par les points P aux abscisses s ; a, b : directions imposées aux deux bouts"""
    n = len(P); h = np.diff(s); p = np.diff(P, axis=0) / h[:, None]; A = np.zeros((n, n)); B = np.zeros((n, P.shape[1])); A[0, 0] = A[-1, -1] = 1; B[0], B[-1] = a, b; i = np.arange(1, n - 1)
    A[i, i - 1] = h[1:]; A[i, i + 1] = h[:-1]; A[i, i] = 2 * (h[1:] + h[:-1]); B[1:-1] = 3 * (h[1:, None] * p[:-1] + h[:-1, None] * p[1:]); return np.linalg.solve(A, B)


def courbe(P, s, D, u):
    """points de la courbe aux abscisses u"""
    u = np.asarray(u, float); i = np.clip(np.searchsorted(s, u, side="right") - 1, 0, len(P) - 2); h = (s[i + 1] - s[i])[:, None]; t = (u - s[i])[:, None] / h; return _hermite(t, P[i], P[i + 1], D[i] * h, D[i + 1] * h)


def tourne(v, u, a): return v * np.cos(a) + np.cross(u, v) * np.sin(a) + u * (u @ v) * (1 - np.cos(a))


def sans_torsion(X, T, n0):
    """normales transportées le long de la courbe sans tourner autour d'elle"""
    n = n0 - (n0 @ T[0]) * T[0]; N = [n / np.linalg.norm(n)]
    for i in range(len(X) - 1):
        v = X[i + 1] - X[i]; c = v @ v; r = N[i] - 2 / c * (v @ N[i]) * v; t = T[i] - 2 / c * (v @ T[i]) * v; w = T[i + 1] - t; c = w @ w; n = r - (2 / c * (w @ r) * w if c > 1e-14 else 0); n = n - (n @ T[i + 1]) * T[i + 1]; N.append(n / np.linalg.norm(n))
    return np.array(N)


def cotes_a_plat(T): n = np.cross(T, [0, 1.0, 0]); return n / np.linalg.norm(n, axis=-1, keepdims=True)      # direction du brin A (négatif) pour un câble posé à plat


def _forme(v):
    u = min(max(v, 0.0), 1.0) * (NV - 1); i = min(int(u), NV - 2); t = u - i; out = []
    for Q in (FORMES, TORSION): m = [(Q[min(j + 1, NV - 1)] - Q[max(j - 1, 0)]) / (min(j + 1, NV - 1) - max(j - 1, 0)) for j in (i, i + 1)]; out.append(Q[i] if t == 0 else _hermite(t, Q[i], Q[i + 1], *m))
    return out


def os_(v):
    """repères des os de la partie souple : origine sur l'axe de la paire, X vers le brin A, Z vers la fiche"""
    X, psi = _forme(v); F = fiche(v); T = pentes(X, S_OS, T_JONCTION, -F[:3, 2]); T /= np.linalg.norm(T, axis=1)[:, None]; N = sans_torsion(X, T, cotes_a_plat(T[0])); out = []
    for x, t, n, a in zip(X, T, N, psi): n = tourne(n, t, a); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = n, np.cross(t, n), t, x; out.append(M)
    return out


OS_SOL = os_(0.0)


def poses(v):
    if v <= 0: return OS_SOL
    L = os_(v); L[0] = OS_SOL[0]; L[-1] = fiche(v) @ _FS @ OS_SOL[-1]; return L      # premier os immobile ; le dernier est solidaire de la fiche


# ================================================================== groupes
GROUPES = {"CROCHET_D": dict(anim="cable", parent="CHARIOT", origine=pivot(0)[0]), "CROCHET_G": dict(anim="cable", parent="CHARIOT", origine=pivot(1)[0]), "CABLE_RANGE": dict(anim="cable", parent="CHARIOT", origine=(0, 0, 0)), "CABLE_FIXE": dict(anim="cable", parent="SOL", origine=(0, 0, 0)), "FICHE": dict(anim="cable", parent="SOL", origine=tuple(FICHE_SOL[:3, 3] + MAIN * FICHE_SOL[:3, 2]))}
CHAINES = {"CABLE": dict(cle="cable", repos=OS_SOL, poses=poses)}


def pose(M, e):
    v = e["cable"]; a = CROCHETS["rabat"] * G.lisse(v, 0, .06)
    return {"CROCHET_D": M["CHARIOT"] @ G.matrice(*pivot(0), -a), "CROCHET_G": M["CHARIOT"] @ G.matrice(*pivot(1), a), "CABLE_RANGE": M["CHARIOT"], "CABLE_FIXE": M["SOL"], "FICHE": M["SOL"] @ (fiche(v) @ _FS if v > 0 else np.eye(4))}


if __name__ == "__main__":
    print("câble : %.0f in (%.2f m) de la bouche à la fiche, fiche comprise %.2f m ; %d os" % (L_SOL, L_SOL * .0254, (L_SOL + LF) * .0254, NOS)); print("fiche au sol : face avant", np.round(FICHE_SOL[:3, 3], 1), "; branchée", np.round(fiche(1)[:3, 3], 2))
