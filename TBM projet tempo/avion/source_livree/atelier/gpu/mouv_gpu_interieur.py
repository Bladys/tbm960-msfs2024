# -*- coding: utf-8 -*-
"""Mouvements de l'intérieur du groupe de parc : vérin à gaz de la porte (corps sur la caisse, tige sur la porte) et rotors des deux ventilateurs.

Points donnés en millimètres vrais : s vers l'arrière depuis la face avant, z hauteur au-dessus du sol (déjà réduite, ce n'est pas la hauteur de planche), lat vers la gauche.
Vérin [E] : les points de G.VERIN (s 1000, lat 250 et 352) demandent 288 mm de course pour 277 mm fermé, ce qu'aucun vérin ne sait faire. Points retenus : fermé 340 mm, ouvert 532 mm, course 193 mm ;
bras de levier de -26 mm porte fermée (il la plaque) et de +179 mm porte ouverte (il la tient)."""
import numpy as np
import cotes_gpu as G


def P(s, z, lat): return np.array([lat, z, -s], float) / 25.4


VERIN = dict(s=262.0, fixe=(840.0, 322.0), porte=(1180.0, 334.0))                 # (z, lat) de la rotule de la caisse et de celle de la porte fermée
FIXE, PORTE = P(VERIN["s"], *VERIN["fixe"]), P(VERIN["s"], *VERIN["porte"])
VENT = dict(s=1787.0, z=1104.0, lat=292.0)                                        # centre des ventilateurs : au milieu du bras horizontal de la grille en L ; lat : face extérieure de la platine
CENTRE = {"G": P(VENT["s"], VENT["z"], VENT["lat"]), "D": P(VENT["s"], VENT["z"], -VENT["lat"])}

GROUPES = {
    "VERIN_CORPS": dict(anim="porte", parent="CHARIOT", origine=tuple(FIXE)),
    "VERIN_TIGE": dict(anim="porte", parent="PORTE", origine=tuple(PORTE)),
    "VENTILO_G": dict(anim="ventilo", parent="CHARIOT", origine=tuple(CENTRE["G"])),
    "VENTILO_D": dict(anim="ventilo", parent="CHARIOT", origine=tuple(CENTRE["D"])),
}


def bout_porte(e):
    """position de la rotule de la porte dans le repère du chariot"""
    return G.applique(G.matrice(*G.CHARNIERE, G.angle_porte(e)), PORTE)


def pose(M, e):
    C = M["CHARIOT"]; Q = bout_porte(e); X = np.array([1.0, 0, 0]); t = 360.0 * e["ventilo"]
    return {"VERIN_CORPS": C @ G.vise(FIXE, PORTE, FIXE, Q), "VERIN_TIGE": C @ G.vise(PORTE, FIXE, Q, FIXE),
            "VENTILO_G": C @ G.matrice(CENTRE["G"], CENTRE["G"] + X, t), "VENTILO_D": C @ G.matrice(CENTRE["D"], CENTRE["D"] + X, t)}


if __name__ == "__main__":
    for v in (0, .12, .3, .6, 1):
        print("porte %.2f : vérin %.0f mm" % (v, 25.4 * np.linalg.norm(bout_porte(dict(porte=v)) - FIXE)))
