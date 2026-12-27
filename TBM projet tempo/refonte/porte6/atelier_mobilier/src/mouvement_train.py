# -*- coding: utf-8 -*-
"""Articulation du train avant : hierarchie des noeuds et images des animations, d'apres la cinematique de cotes_train.py (numpy seul, sans Blender).

Trois animations, comme le demande la documentation MSFS 2024 :
  TRAIN_AVANT            images 0 a 200 : rentre -> sorti, roue pendante ; images 200 a 400 : amortisseur detendu -> comprime a fond
  TRAIN_AVANT_DIRECTION  images 0 a 360 : un tour complet de la partie tournante, sens horaire vu de dessus (une image par degre) ; le mecanisme s'arrete a 28 degres
  TRAIN_AVANT_ROUE       images 0 a 8 : un tour de roue, sens de la marche avant
Chaque noeud n'appartient qu'a une animation : les trois se combinent librement."""
import math
import numpy as np
import cotes_train as K

IMAGES, SORTI = 400, 200
STATIQUE = SORTI + (IMAGES - SORTI) * K.DETENTE / (K.DETENTE + K.ECRASEMENT)      # image ou l'avion est pose
# groupe : (parent, animation, origine du noeud dans H, axe Z du noeud dans H, axe X)
X_, LEG, AV = (1.0, 0, 0), K.dt(0, 1, 0), (0, 0, 1.0)
_ch = {c: K._charniere(c) for c in (1, -1)}; _b = {c: (K._bout(c, 0), K._pt(K.m_porte(c, K.ouverture(c)), K.accroche(c))) for c in (1, -1)}
_v = np.array(K.VERIN_AR); _o = np.array(K.AXE_VERIN)
NOEUDS = {
    "JAMBE": ("FIXE", "G", K.PIVOT, LEG, X_), "TOURNANT": ("JAMBE", "D", K.t(0, 13.2, 0), LEG, X_), "COULISSANT": ("TOURNANT", "G", K.t(0, 9.0, 0), LEG, X_), "ROUE": ("COULISSANT", "R", K.t(*K.AXE), X_, AV),
    "COMPAS_HAUT": ("TOURNANT", "G", K.t(*K.COMPAS_HAUT_T), X_, AV), "COMPAS_BAS": ("COULISSANT", "G", K.t(*K.COMPAS_BAS_T), X_, AV),
    "AMORT_CORPS": ("JAMBE", "D", K.t(*K.AMORT["fixe"]), LEG, X_), "AMORT_TIGE": ("JAMBE", "D", K.t(*K.AMORT["mobile"]), LEG, X_),
    "VERIN_CORPS": ("FIXE", "G", K.VERIN_AR, _o - _v, X_), "VERIN_TIGE": ("FIXE", "G", K.AXE_VERIN, _o - _v, X_), "ARBRE_PORTES": ("FIXE", "G", K.ARBRE, X_, AV),
    "PORTE_G": ("FIXE", "G", _ch[1][0], _ch[1][1], X_), "PORTE_D": ("FIXE", "G", _ch[-1][0], _ch[-1][1], X_), "BIELLE_PORTE_G": ("FIXE", "G", _b[1][0], _b[1][1] - _b[1][0], X_), "BIELLE_PORTE_D": ("FIXE", "G", _b[-1][0], _b[-1][1] - _b[-1][0], X_),
    "LEVIER_GALET_G": ("FIXE", "D", K.t(K.DIR_ARBRE["x"], 29.0, K.DIR_ARBRE["z"]), LEG, X_), "LEVIER_GALET_D": ("FIXE", "D", K.t(-K.DIR_ARBRE["x"], 29.0, K.DIR_ARBRE["z"]), LEG, X_), "BIELLE_LIAISON": ("FIXE", "D", K.bout_liaison(-1), LEG, X_),
    "BIELLE_DIRECTION": ("FIXE", "D", K.BIELLE_DIR_AV, (0, 1.0, 0), X_), "LEVIER_RELAIS": ("FIXE", "D", K.RELAIS_P, (0, 1.0, 0), X_), "BIELLE_RESSORT": ("FIXE", "D", K.RELAIS_A, AV, X_),
}
ANIMATIONS = dict(G="TRAIN_AVANT", D="TRAIN_AVANT_DIRECTION", R="TRAIN_AVANT_ROUE")
REMPLACEES = ("VENTRE_ARRIERE", "VENTRE_PANNEAU_PURGE", "VENTRE_VIS")      # pieces provisoires du ventre : l'avion complet montre a leur place la peau du fuselage, son panneau de filtre et ses vis


def etat_image(anim, i):
    """Matrices de tous les groupes a l'image i d'une animation, les deux autres etant neutres."""
    if anim == "G":
        return K.etat(i / SORTI, None, 0, 0) if i <= SORTI else K.etat(1.0, -K.DETENTE + (K.DETENTE + K.ECRASEMENT) * (i - SORTI) / (IMAGES - SORTI), 0, 0)
    if anim == "D":                                                  # sens horaire vu de dessus = roue vers la droite = braquage negatif
        b = -(i if i <= 180 else i - 360); return K.etat(1.0, 0.0, b, 0)
    return K.etat(1.0, 0.0, 0.0, 45.0 * i)


def images(anim):
    """Images cles : toutes pendant la rentree, serrees autour du neutre pour la direction."""
    if anim == "G":
        return list(range(0, SORTI + 1)) + list(range(SORTI + 4, IMAGES + 1, 4))
    if anim == "D":
        return sorted(set(list(range(0, 33)) + list(range(33, 330, 3)) + list(range(328, 361)) + [180, 181]))
    return list(range(9))
