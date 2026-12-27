# -*- coding: utf-8 -*-
"""Cotes des cales de roue. Repere de la famille, en pouces, memes axes que l'avion : x = GAUCHE, y = hauteur au-dessus du sol, a = vers l'avant ; origine = point de contact de la roue avec le sol, sous l'essieu.

Bloc : cale d'aviation en caoutchouc vulcanise noir, longue de 300 mm, haute de 130, zone de travail (pente nervuree) de 155 mm, 3,9 kg [D] fabricant Tarmac Equipements, ref. 950150 / 950151 ;
c'est le modele du commerce le plus proche des paires noires a ruban jaune et corde jaune et noire vues sous les TBM 960 N960SA (Jersey, 2023) et D-FOXX (Edimbourg) [P]. Les cales de F-HAHF au salon EBACE 2023 sont plus grosses (170 x 150 mm, cinq nervures de chaque cote du ruban), sans corde, avec une poignee d'acier : pas le meme moule. Profil releve sur la photo du fabricant, camera calculee : ecart 2,8 pixels, soit un demi-millimetre [M].
Deux cales par roue, reliees par une corde torsadee trois torons, deux jaunes et un noir [P]."""
import math
import numpy as np

IN = 25.4
mm = lambda v: np.asarray(v, float) / IN
P3 = lambda x, y, a: np.array([x, y, a], float)

# ------------------------------------------------------------------ profil du bloc, mm : (u, z), u = distance au plan median, z = hauteur
LONG, HAUT, PENTE = 300.0, 130.0, 60.5                                             # longueur le long de l'essieu, hauteur, pente des deux flancs (degres)
CREUX = (38.0, 68.2)                                                               # milieu du creux lisse ou est colle le ruban reflechissant
L_CREUX, PAS_NERV, SAILLIE, FOND, BAS = 15.5, 14.1, 3.4, 1.0, 1.4                   # demi-largeur du creux ; pas des nervures ; hauteur du dessus des nervures et du fond des gorges, au-dessus du creux ; les trois nervures du bas sont en retrait de BAS
TROU = (0.0, 48.0, 12.4)                                                           # trou de la corde, de part en part : u, z, rayon
RUBAN = (-139.0, 61.0)                                                             # ruban orange : 200 mm sur les 300, du bout du noeud vers celui de la corde [P] N960SA, Jersey 2023 : il s'arrete aux deux tiers de la cale
_t = np.array([math.cos(math.radians(PENTE)), -math.sin(math.radians(PENTE))]); _n = np.array([math.sin(math.radians(PENTE)), math.cos(math.radians(PENTE))])


def flanc(s, e): return np.array(CREUX) + s * _t + e * _n                          # point du flanc : s le long de la pente (vers le bas), e en saillie


def _demi():
    """demi-profil (u >= 0) du sommet a la base : arrondi du sommet, trois nervures, creux du ruban, trois nervures, arrondi du pied"""
    P = [(0.0, HAUT), (3.2, HAUT - .5), (6.3, HAUT - 2.2), (8.9, HAUT - 5.0), (10.9, HAUT - 8.8)]
    def nervure(c, m=0.0): return [flanc(c + d, e - m) for d, e in ((-5.6, FOND), (-4.9, FOND + 1.5), (-4.1, SAILLIE - .35), (-3.0, SAILLIE), (3.0, SAILLIE), (4.1, SAILLIE - .35), (4.9, FOND + 1.5), (5.6, FOND))]
    b = L_CREUX + 5.8; P += [flanc(-b - 2 * PAS_NERV - 7.0, FOND)]
    for k in (2, 1, 0): P += nervure(-b - k * PAS_NERV)
    P[-1] = flanc(-L_CREUX - .5, .4); P += [flanc(-L_CREUX, 0), flanc(L_CREUX, 0), flanc(L_CREUX + .5, .4)]
    for k in (0, 1, 2): P += nervure(b + k * PAS_NERV, BAS)[1 if k == 0 else 0:]
    return np.array(P + [flanc(b + 2 * PAS_NERV + 7.0, FOND - BAS), (67.6, 17.4), (69.9, 13.6), (70.2, 9.8), (69.3, 5.6), (66.9, 2.2), (63.2, .4), (60.4, 0.0)])


def profil():
    """contour ferme du bloc, en pouces, sens direct dans le plan (u, z)"""
    D = _demi(); G = D[1:][::-1] * [-1, 1]; return [tuple(p / IN) for p in np.vstack([D[::-1], G[::-1]])]


DEMI_PIED = float(_demi()[:, 0].max())                                              # demi-largeur au pied, mm


def u_travail(z=0.0):
    """distance (mm) du plan median a la droite des dessus de nervures, a la hauteur z : c'est elle qui touche le pneu"""
    e = SAILLIE - BAS / 2; s = (CREUX[1] + e * _n[1] - z) / -_t[1]; return float(CREUX[0] + s * _t[0] + e * _n[0])


# ------------------------------------------------------------------ roues : rayon libre, rayon avion pose (pouces), largeur du pneu
ROUES = dict(AV=dict(r=6.94, pose=6.40, l=4.95, nom="roue avant, pneu 5.00-5"), PR=dict(r=8.80, pose=7.50, l=5.60, nom="roue principale, pneu 18 x 5,5"))
JEU_PNEU = 2.0                                                                      # mm entre la nervure et le pneu : cale poussee contre la roue


def ecart(cle):
    """distance (pouces) entre le point de contact de la roue et le plan median de chaque cale : la droite des nervures est tangente au pneu"""
    R = ROUES[cle]; c, s = math.cos(math.radians(PENTE)), math.sin(math.radians(PENTE)); d = ((R["r"] + JEU_PNEU / IN) - R["pose"] * c) / s; return d + u_travail() / IN


# ------------------------------------------------------------------ corde : trois torons commis a droite
D_CORDE = 16.0 / IN; R_TORON = D_CORDE / 2 / (1 + 2 / math.sqrt(3)); R_HELICE = 2 / math.sqrt(3) * R_TORON; PAS_CORDE = 49.0 / IN      # diametre 15 a 17 mm [M], rayon d'un toron, rayon de l'helice des torons, pas 43 a 58 mm [M]
PAS_PT = .161                                                                       # pas des points de la corde : douze par tour de toron
PAS_NOEUD = .070                                                                    # plus serre dans les noeuds, qui se regardent de pres
DECALE = dict(AV=.35, PR=.45)                                                       # les cales depassent un peu plus du cote de la corde (pouces)
TOURNE = dict(AV=(1.2, -1.8), PR=(-1.5, 2.1))                                       # posees a la main : quelques degres de travers, avant puis arriere
A_AVANT = 60.0                                                                      # dans le fichier de travail, le jeu de la roue avant est 60 in devant celui de la roue principale ; l'export remet chacun a son origine


def place(cle, bout):
    """matrice du bloc : (x le long du bloc, z, u) en pouces -> repere de la famille ; bout = +1 cale de devant, -1 cale de derriere"""
    q = math.radians(TOURNE[cle][0 if bout > 0 else 1]); c, s = math.cos(q), math.sin(q); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = (c, 0, s), (0, 1, 0), (-s, 0, c); M[:3, 3] = DECALE[cle], 0, bout * ecart(cle) + (A_AVANT if cle == "AV" else 0); return M


def applique(M, P): P = np.asarray(P, float); return P @ M[:3, :3].T + M[:3, 3]


def spline(P, pas=.12):
    """courbe lisse passant par des points (Catmull-Rom centripete), a pas constant"""
    P = np.asarray(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); Q = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]; t0 = 0.0; t1 = t0 + np.linalg.norm(p1 - p0) ** .5; t2 = t1 + np.linalg.norm(p2 - p1) ** .5; t3 = t2 + np.linalg.norm(p3 - p2) ** .5; t = np.linspace(t1, t2, 40, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3; B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; Q.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    return pas_constant(np.vstack(Q + [P[-2:-1]]), pas)


def pas_constant(Q, pas):
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(2, int(round(l[-1] / pas)) + 1); u = np.linspace(0, l[-1], n); return np.stack([np.interp(u, l, Q[:, k]) for k in range(3)], 1)


NOEUD = np.load(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "noeud.npy"))      # ligne moyenne d'un noeud simple serre, en diametres de corde ; brin tendu vers +Z
EP_RONDELLE, D_RONDELLE = mm(3.0), mm(42.0)                                          # rondelle entre le noeud et le bloc [E]


def corde(cle):
    """lignes moyennes de la corde (pouces) : [noeud de devant, brin exterieur, noeud de derriere] ; le brin cache dans les deux trous n'est pas dessine"""
    R = []; L2 = LONG / IN / 2; zt = TROU[1] / IN; Ma, Mr = place(cle, 1), place(cle, -1); D = D_CORDE
    for M in (Ma, Mr):                                                              # noeud au bout interieur : brin tendu vers +x, dans le trou
        Q = NOEUD[(NOEUD[:, 2] > -3.1) & (NOEUD[:, 2] < 4.4)] * D; k = 0 if M is Ma else 1; q = math.radians((35, 160)[k]); c, s = math.cos(q), math.sin(q); X = Q[:, 0] * c - Q[:, 1] * s; Y = Q[:, 0] * s + Q[:, 1] * c; t = np.clip((Q[:, 2] / D - .9) / 1.4, 0, 1); t = t * t * (3 - 2 * t); X, Y = X * (1 - t), Y * (1 - t)      # le brin tendu rejoint l'axe du trou
        x0 = -L2 - EP_RONDELLE - 1.72 * D; P = np.stack([x0 + Q[:, 2], zt - .10 * (1 - t) + Y, X], 1); R.append(pas_constant(applique(M, P), PAS_NOEUD))
    r = D / 2; e1, e2 = Ma, Mr; loin = dict(AV=(9.6, 10.4, 8.4), PR=(8.2, 9.6, 7.4))[cle]; p = lambda M, x, y, u=0.0: applique(M, [x, y, u]); A0 = A_AVANT if cle == "AV" else 0.0; x0 = L2 + DECALE[cle]; g = ecart(cle)
    P = [p(Ma, L2 - 1.3, zt), p(Ma, L2 - .1, zt - .02), p(Ma, L2 + 1.0, zt - .22, -.05), p(Ma, L2 + 2.3, zt - .95, -.25), p(Ma, L2 + 3.6, r + .12, -.7), p(Ma, L2 + 5.2, r, -1.6),
         (x0 + loin[0], r, A0 + .42 * g), (x0 + loin[1], r + .02, A0 - .05 * g), (x0 + loin[2], r, A0 - .55 * g), p(Mr, L2 + 5.0, r, 1.2), p(Mr, L2 + 3.3, r + .16, .45), p(Mr, L2 + 2.1, zt - .85, .15), p(Mr, L2 + .95, zt - .20, .02), p(Mr, L2 - .1, zt - .02), p(Mr, L2 - 1.3, zt)]
    Q = spline(P, PAS_PT); Q[:, 1] = np.maximum(Q[:, 1], r); return [R[0], Q, R[1]]


def triedre(P):
    """tangente, deux directions en travers (sans torsion propre) et abscisse le long de la ligne moyenne P"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = np.cross(T[0], (0, 1, 0) if abs(T[0][1]) < .9 else (1, 0, 0)); N = []
    for t in T: n = n - (n @ t) * t; n = n / np.linalg.norm(n); N.append(n)
    N = np.array(N); return T, N, np.cross(T, N), l


# section du tube de la corde, par toron : (angle autour de la corde depuis le milieu du toron, rayon / rayon de la corde) ; le premier point est au fond du sillon. Le galbe rond des torons est dans le relief de la planche (patine_cales.py)
SECTION = dict(fine=((-60.0, .66), (-32.0, .86), (0.0, 1.025), (32.0, .86)), simple=((-60.0, .66), (-32.0, .86), (0.0, 1.025), (32.0, .86)))
PAS_ANNEAU = dict(fine=.220, simple=PAS_CORDE / 8)                                  # pouces entre deux anneaux : noeuds, brin exterieur


def torons(P, phase=0.0):
    """les trois torons enroules autour de la ligne moyenne P (helice a droite) : [(points, 'j' ou 'n')]"""
    P = np.asarray(P, float); T, N, B, l = triedre(P); R = []
    for k in range(3): q = phase + 2 * math.pi * (l / PAS_CORDE + k / 3); R.append((P + R_HELICE * (np.cos(q)[:, None] * N + np.sin(q)[:, None] * B), "n" if k == 2 else "j"))
    return R
