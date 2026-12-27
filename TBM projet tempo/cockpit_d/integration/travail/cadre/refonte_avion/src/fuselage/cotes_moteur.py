# -*- coding: utf-8 -*-
"""
Cotes du moteur PT6E-66XT, de son entourage et du capot du TBM 960. Unites : pouces et degres.
Repere commun avec l'helice : x droite vu de face (= cote gauche de l'avion), y haut, a vers le nez.
  e = distance derriere la bride d'helice (a = -3,66 - e)     s = distance derriere le cone (a = -3,85 - s)

Origine de chaque cote :  [O] document officiel (EASA IM.E.008, PIM TBM 960)
                          [P] mesuree sur les vues officielles Pratt & Whitney du PT6E-66XT (41,4 px par pouce)
                          [D] mesuree sur les trois vues officielles Daher du TBM 960
                          [F] mesuree sur la photo Daher calee sur les pales      [V] lue sur la video   [E] estimee
"""
import math
import numpy as np
from cotes import _pchip, A_CONE_AR, R_CONE

# ------------------------------------------------------------------ bord avant du capot, autour du cone
BORD_A0, BORD_KX, BORD_KY = -4.85, .0524, .0175      # [F] plan du bord avant : a = BORD_A0 + BORD_KX * x + BORD_KY * y ; fente reguliere de 0,50 in derriere le cone, dont l'axe est tourne de 3 deg a droite et de 1 deg vers le bas

LONGUEUR_MOTEUR = 67.98          # [O] 1726,8 mm
DIAMETRE_MOTEUR = 18.97          # [O] 481,8 mm
MASSE_MOTEUR = 241.8             # [O] kg a sec
PUISSANCE = 667                  # [O] kW, soit 895 SHP

# ------------------------------------------------------------------ moteur
E_BRIDE = (0.0, 0.53)            # [P] bride d'helice, diametre 5,46
R_BRIDE = 2.73
E_REDUCTEUR = (3.50, 10.55)      # [P]
R_REDUCTEUR = 7.25
E_CONDUIT = (10.92, 23.7)        # [P] conduit d'echappement
R_CONDUIT = (6.95, 8.92)
E_PORT = 16.9                    # [P] centre des deux sorties d'echappement
Y_PORT = -0.55
R_PORT = 4.47
X_PORT = 9.30                    # plan de la bride de sortie
E_BRIDE_C = (23.7, 24.4)         # [P] plus grand diametre du moteur
R_BRIDE_C = DIAMETRE_MOTEUR / 2
# Derriere la bride C, les stations suivent le compartiment vu sur la video : le voyant d'huile y est 1,9 in plus pres de la bride d'helice que sur les vues
# officielles (e 53,8), et le plenum enferme les ecrans 2 et 3. Entre parentheses : station lue sur les vues officielles, perspective corrigee.
R_GAZ = 9.06                     # [P] carter du generateur de gaz, e 24,4 a 30,2
E_INJECTEURS = 28.75             # [P] 14 injecteurs, premier a 12,6 deg, 1,5 in devant l'ecran 1 (30,2)
E_ECRANS = (30.22, 39.10, 49.38)      # [P] [V] face avant des trois ecrans de tole : 1 juste devant la levre du plenum (31,3 ou 32,4 selon le calage) ; 2 (39,1 ou 39,4) ; 3 contre la paroi arriere du plenum, dedans (52,3)
R_ECRAN_3 = 11.60                # l'ecran 3 (R 12,5 au coin du bas) est rogne a ce rayon pour tenir dans la virole du plenum
E_P3, E_VANNE = 41.90, 41.65     # [P] prise P3 (43,1) et vanne de decharge (42,7), entre l'ecran 2 et le joint bleu avant
E_JOINT_AV, E_JOINT_AR = (44.04, 44.86), (48.54, 49.35)      # [P] joints bleus : 0,8 in de large
E_VOYANT, TH_VOYANT = 51.89, 30.0      # [V] centre du voyant d'huile, a = -55,55 : ses vis triangulees sur deux images de la video (ecarts de 2 a 7 px)
TH_INJECTEURS = [12.6 + 360 / 14 * k for k in range(14)]
E_ANNEAU = (34.4, 37.3)          # [P] anneau de fixation usine
R_ANNEAU = 9.62
E_GRILLE = (44.75, 48.72)        # [P] entree d'air grillagee, 4 in (46,9 a 51,1)
R_GRILLE = 8.55
E_RESERVOIR = (49.50, 53.85)     # [P] reservoir d'huile integre, 12 l, jusqu'a sa bride arriere, 2 in derriere le centre du voyant
R_RESERVOIR = 8.6

# ------------------------------------------------------------------ capot : lignes principales en fonction de s
_S = [0.25, 1.1, 2.2, 3.2, 5.3, 7.3, 8.4, 12.0, 16.0, 20.0, 24.0, 28.0, 32.2, 34.3, 38.4, 42.6, 46.7, 50.9, 55.0, 59.2, 65.4, 70.0, 74.0]
_L = [10.15, 10.42, 10.95, 11.40, 12.25, 12.98, 13.32, 14.78, 16.10, 17.35, 18.55, 19.70, 20.75, 21.15, 22.10, 23.05, 23.75, 24.45, 24.90, 25.15, 25.50, 25.65, 25.75]      # [D] demi-largeur, raccordee au cone
demi_largeur = _pchip(_S, _L)
_St = [0.25, 1.5, 4.2, 7.5, 14.1, 20.7, 27.3, 32.3, 40.6, 48.9, 57.1, 65.4, 69.5, 74.0]
_Ht = [10.15, 10.68, 11.33, 11.75, 12.40, 13.00, 13.60, 14.00, 14.55, 15.25, 15.90, 16.50, 16.75, 17.10]                                                                 # [D] ligne de dessus
hauteur = _pchip(_St, _Ht)
_Sb = [4.25, 5.0, 5.8, 7.5, 9.1, 12.5, 17.4, 20.7, 27.3, 32.3, 40.0, 55.0, 70.0, 74.0]
_Hb = [21.48, 21.72, 21.94, 22.27, 22.47, 22.75, 23.04, 23.2, 23.4, 23.6, 24.0, 24.55, 25.0, 25.1]                                                                         # [D] ligne de dessous ; [V] [F] pres de la levre
creux = _pchip(_Sb, _Hb)
leve = _pchip([4.25, 5.8, 7.5, 9.1, 12.5, 17.4, 20.7, 27.3, 32.3, 41.0, 45.0, 50.0, 56.0, 64.0, 74.0], [0, .03, .13, .25, .44, .58, .63, .53, .50, .50, .38, .22, .10, 0, 0])      # [M] releve de la ligne basse : silhouettes de N961PG, N330KT et F-HAHF, droites sur les trois photos ; la charniere des trappes du train suit (cotes_train.y_ventre)

S_JOINT_AV = 31.6                # [D] [F] joint avant des portes : 32,0 au sommet, 31,3 au bas des portes, 31,1 plus bas
S_JOINT_AR = 69.3                # [D] joint arriere
S_CLOISON = 71.0                 # [E] cloison pare-feu
Y_PORTE = (-6.12, -7.28)         # [D] [F] bas des portes superieures, a l'avant et a l'arriere
DECOUPE = dict(s=14.2, y=0.12, r=4.33)      # [F] 14,45 et rayon 4,30 ; [D] 13,6 et 4,43 : decoupe d'echappement
# Prise d'air : huit images 4K de la video et les deux photos Daher ont ete resolues ensemble (cameras et contours 3D), puis recoupees avec la vue de face officielle.
#   contour = (demi-largeur, hauteur au dessus du centre, au dessous, exposant du haut, du bas, centre y, creux au milieu)
LEVRE = dict(s0=2.15, s1=4.25)                                      # [V] [F] nez et joint arriere ; longueur 2,1 in [D]
CRETE = (9.85, 4.03, 2.68, 4.8, 3.7, -15.83, 1.07)                  # [D] vue de face 9,88 ; [V] arete du nez de levre
NEZ = (9.37, 4.08, 1.89, 4.25, 3.83, -16.17, 1.25); S_NEZ = 2.31      # [V] bord de l'ouverture, la ou le reflet du ciel s'arrete : 18,7 x 6,0 pouces
BAGUE = (9.02, 3.24, 1.44, 3.47, 4.41, -16.035, 1.37)                   # [V] fin de la levre polie, debut de la tuyere composite
S_BAGUE = 3.98
COL = (9.03, 2.59, 2.67, 2.63, 4.85, -15.69, 1.58)                    # [V] couronne gris clair au fond de la tuyere
S_COL = 10.27
ECOPE = dict(s0=6.95, s1=22.35, y0=-6.5, y1=(-3.4, -11.4))    # [D] [F] ecope laterale : pointe avant, bord arriere vertical
DECALAGE_REEL = dict(x=-1.0, cap=1.05)      # [D] nez reel : environ 1 in vers la droite de l'avion et 1,05 deg ; le modele est symetrique


def s_de(e):
    return e - 0.19


def entre(p, q, t):
    """Coupe intermediaire entre deux contours de prise d'air."""
    return tuple(a + (b - a) * t for a, b in zip(p, q))


def contour_prise(p, n=240, d=0.0):
    """Contour ferme d'une coupe de la prise d'air : superellipse dont le milieu s'abaisse autour du cone ; d : decalage vers l'exterieur."""
    a, bh, bb, nh, nb, y0, q = p; t = np.linspace(0, 2 * math.pi, 1441); c, s = np.cos(t), np.sin(t); e = np.where(s >= 0, nh, nb); u = np.sign(c) * np.abs(c) ** (2 / e); v = np.sign(s) * np.abs(s) ** (2 / e)
    x = np.cos(t); w = np.sign(s) * np.maximum(0, 1 - np.abs(x) ** e) ** (1 / e); P = np.stack([np.r_[u, x], np.r_[v, w]], 1); P = P[np.argsort(np.mod(np.arctan2(P[:, 1], P[:, 0]) + 1e-12, 2 * math.pi), kind="stable")]            # points serres a la fois sur les flancs et au milieu
    Q = np.stack([(a + d) * P[:, 0], y0 + P[:, 1] * (np.where(P[:, 1] >= 0, bh, bb) + d) - q * (1 - P[:, 0] ** 2)], 1); Q = np.vstack([Q, Q[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; g = np.linspace(0, L[-1], n, endpoint=False)
    return np.stack([np.interp(g, L, Q[:, i]) for i in (0, 1)], 1)

# ------------------------------------------------------------------ bouchon de remplissage d'huile : images de l'animation (0 a 100)
VISSE, TOUR_BOUCHON = (0, 28), -90.0                    # quart de tour
# [E] puis le bouchon sort de sa goulotte, passe entre la poutre centrale et le compresseur de climatisation et ressort par l'ouverture
# de la porte gauche : (deplacement x, y, z en pouces, images de debut et de fin). Degagement controle par verifier_mouvements.py.
CHEMIN_BOUCHON = [((.422, .803, -.422), (28, 42)), ((-1.05, .25, -.45), (41, 52)), ((-.97, 1.85, .87), (49, 62)), ((0, 1.60, 2.10), (57, 72)), ((3.02, 3.30, 3.00), (66, 86)), ((2.2, 3.4, .6), (80, 98))]
