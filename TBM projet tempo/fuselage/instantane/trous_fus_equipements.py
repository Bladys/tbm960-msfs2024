# -*- coding: utf-8 -*-
"""Trous de la peau demandes par le module equipements (numpy seul) : entree d'air de secours RAM AIR, trappe de la balise ELT, grille du condenseur, prises statiques.
Contours releves sur photos calees (N90KJ, N14NX, N961PG ; ecart entre photos .1 a .6 po), en (a, y) ou (x, a), puis portes dans la Carte (u, a) d'origine theta0.
pieces_fus_equipements.py se sert des memes fonctions : le trou et la piece qui le bouche ont toujours le meme trace."""
import math
import numpy as np
import tolerie as T

# ------------------------------------------------------------------ cotes communes au trou et a la piece
RAM = dict(x=-6.2, a=-91.95, R=1.20)                                             # centre triangule sur deux paires de photos [R], diametre 60 mm d'apres le TBM 850 [E]
ELT = [(-308.45, 20.62), (-302.07, 20.2), (-302.32, 15.23), (-308.75, 15.85)]      # coins de la trappe de balise (a, y), flanc droit [M]
R_ELT = 1.2
GRILLE = [(-290.90, -.24), (-279.2, -2.42), (-279.55, -9.6), (-291.05, -7.64)]     # coins de la plaque a ouies du condenseur (a, y), flanc droit [M]
R_GRILLE = [1.25, 1.1, .9, 1.2]
STATIQUE = {"d": (-312.25, 7.25), "g": (-311.5, 7.1)}                             # centres des prises statiques (a, y) [M] : droite sur N90KJ et N961PG, gauche sur F-HAHF, une photo d'usine et N960DH


def cercle(R, n):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); return np.stack([np.cos(t), np.sin(t)], 1) * R


def carte_ram(): return T.Carte(-20.0)
def carte_elt(): return T.Carte(-65.0)
def carte_grille(): return T.Carte(-100.0)
def carte_stat(c): return T.Carte(85.0 if c == "g" else -85.0)


def contour_ram(R=RAM["R"], n=32):
    """cercle vu d'en haut, pose sur la peau."""
    return T.direct(carte_ram().dessus(cercle(R, n) + (RAM["x"], RAM["a"])))


def contour_elt(e=0.0):
    """contour de la trappe de balise dans carte_elt(), decale de e vers l'exterieur."""
    return T.decale(T.direct(T.arrondi(carte_elt().flanc(ELT, -1), R_ELT, .15)), e)


def contour_grille(e=0.0):
    """contour de la plaque a ouies dans carte_grille(), decale de e vers l'exterieur."""
    return T.decale(T.direct(T.arrondi(carte_grille().flanc(GRILLE, -1), R_GRILLE, .16)), e)


def contour_stat(c, R=.41, n=24):
    k = carte_stat(c); a, y = STATIQUE[c]; o = k.flanc([(a, y)], 1 if c == "g" else -1)[0]; return T.direct(o + cercle(R, n))


JEU = .022                                                                       # demi-fente autour de la trappe
TROUS = [dict(nom="ram_air", theta0=-20.0, contour=contour_ram().tolist()),
         dict(nom="trappe_elt", theta0=-65.0, contour=contour_elt(JEU).tolist()),
         dict(nom="grille_condenseur", theta0=-100.0, contour=contour_grille(-.40).tolist()),
         dict(nom="statique_d", theta0=-85.0, contour=contour_stat("d").tolist()),
         dict(nom="statique_g", theta0=85.0, contour=contour_stat("g").tolist())]
