# -*- coding: utf-8 -*-
"""Mouvements du module « pupitre » : arrêt d'urgence, bouton de marche, sélecteur, sectionneur arrière ; et plan du pupitre, partagé avec pieces_gpu_pupitre.py. numpy seul, sans Blender.

Longueurs en millimètres VRAIS (hauteurs déjà réduites par G.hauteur) ; les points rendus sont en pouces, repère du chariot.
Repères utiles aux voisins : pupitre(lat, h, d) place un point sur la face des commandes (h lue sur la planche B, d hors de la face) ; arriere(lat, h, d) sur le panneau arrière."""
import numpy as np
import cotes_gpu as G

RETRAIT = G.EP_TOLE + 1.0                                                         # les panneaux noirs passent 1 mm derrière la tôle blanche


def R(h): return float(G.hauteur(h))                                             # hauteur de planche -> hauteur vraie, en mm


def P(s, y, lat): return np.array([lat, y, -s], float) / G.IN                    # mm vrais -> pouces


# ------------------------------------------------------------------ plan des commandes : du bord bas au bord haut de la poche
BAS, HAUT = (np.array([0.0, R(h), -s]) for s, h in (G.PUPITRE_BAS, G.PUPITRE_HAUT))
L_PUPITRE = float(np.linalg.norm(HAUT - BAS)); U = np.array([1.0, 0.0, 0.0]); V = (HAUT - BAS) / L_PUPITRE; N = np.cross(U, V)      # vers la droite de l'opérateur, vers le haut le long du pupitre, vers l'opérateur


def montee(h): return (R(h) - BAS[1]) / V[1]                                      # distance au bord bas du pupitre (mm), pour une hauteur lue sur la planche B


def pupitre(lat, h, d=0.0): return (BAS + lat * U + montee(h) * V + d * N) / G.IN


def arriere(lat, h, d=0.0): return P(G.LONGUEUR - RETRAIT + d, R(h), lat)


# ------------------------------------------------------------------ groupes
ARRET, MARCHE, SELECTEUR = (pupitre(q["lat"], q["h"]) for q in (G.ARRET, G.MARCHE, G.SELECTEUR)); SECT = arriere(G.SECTIONNEUR["lat"], G.SECTIONNEUR["h"]); N_AR = np.array([0.0, 0.0, -1.0])
COURSE_ARRET, TOUR_ARRET, COURSE_MARCHE, TOUR_SELECTEUR, TOUR_SECTIONNEUR = 6.0, 20.0, 3.0, 60.0, 90.0      # mm et degrés ; courses usuelles des commandes de 22 mm [E]
GROUPES = {"ARRET_URGENCE": dict(anim="arret", parent="CHARIOT", origine=tuple(ARRET)), "BOUTON_MARCHE": dict(anim="marche", parent="CHARIOT", origine=tuple(MARCHE)),
           "SELECTEUR": dict(anim="selecteur", parent="CHARIOT", origine=tuple(SELECTEUR)), "SECTIONNEUR": dict(anim="sectionneur", parent="CHARIOT", origine=tuple(SECT))}


def pose(M, e):
    """tours dans le sens des aiguilles d'une montre pour l'opérateur (négatifs autour de la normale sortante) ; tout est à l'identité au repos"""
    C = M["CHARIOT"]
    return {"ARRET_URGENCE": C @ G.tra(-N * COURSE_ARRET / G.IN * e["arret"]) @ G.matrice(ARRET, ARRET + N, -TOUR_ARRET * e["arret"]), "BOUTON_MARCHE": C @ G.tra(-N * COURSE_MARCHE / G.IN * e["marche"]),
            "SELECTEUR": C @ G.matrice(SELECTEUR, SELECTEUR + N, -TOUR_SELECTEUR * e["selecteur"]), "SECTIONNEUR": C @ G.matrice(SECT, SECT + N_AR, -TOUR_SECTIONNEUR * e["sectionneur"])}


if __name__ == "__main__":
    print("pupitre : %.1f mm a %.1f deg, normale" % (L_PUPITRE, np.degrees(np.arctan2(V[1], -V[2]))), np.round(N, 3)); print({k: np.round(v["origine"], 2).tolist() for k, v in GROUPES.items()})
