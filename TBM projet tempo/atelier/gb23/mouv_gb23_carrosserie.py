# -*- coding: utf-8 -*-
"""Mouvements du module « carrosserie » : deux grenouillères à étrier (levier noir + étrier d'acier) et vérin à gaz du capot ; cotes partagées avec pieces_gb23_carrosserie.py. numpy seul, sans Blender.

Longueurs en MILLIMÈTRES dans le repère du chariot (x gauche, h hauteur, a avant) ; les matrices sont en pouces, comme partout.
Commande `capot` : de 0 à 0,10 les grenouillères s'ouvrent (l'étrier monte de 8 mm et quitte le crochet, le levier bascule vers l'extérieur puis vers le bas) ; ensuite l'avant du capot se lève (G.angle_capot) et le vérin s'allonge."""
import math
import numpy as np
import cotes_gb23 as G

# ------------------------------------------------------------------ grenouillère gauche, dans le plan (x, h) ; la droite est symétrique
A_V = G.VERROU_CAPOT["a"]                                                         # milieu de la grenouillère
H_TUBE = 147.0; DH = H_TUBE - 126.0                                               # axe du longeron sous le capot : celui du module châssis (pieces_gb23_chassis.H_L), relevé sur le plan et la photo ; G.LONGERON donne 126, qui vaut pour l'arrière. La grenouillère et le joint du bas le suivent
PIVOT_V = np.array([245.0, 150.0 + DH])                                                # axe du levier, porté par la platine vissée au longeron
TOURILLON = np.array([250.0, 141.0 + DH])                                              # articulation de l'étrier sur le levier (levier fermé)
BARRE = np.array([224.5, 196.5 + DH])                                                  # barre de l'étrier, assise dans le crochet du capot
L_ETRIER = float(np.linalg.norm(BARRE - TOURILLON)); LEVIER_OUVERT, ETRIER_OUVERT = 115.0, 12.0      # degrés : bascule du levier ; inclinaison finale de l'étrier au-dessus de l'horizontale
FIN_VERROU = .10                                                                  # part de la commande `capot` prise par les grenouillères

# ------------------------------------------------------------------ vérin à gaz, côté gauche
VERIN_A, VERIN_B = np.array([181.0, 166.0, 340.0]), np.array([204.5, 490.0, 270.0])      # rotules : au bout de la traverse avant du châssis, sur le flanc du capot (fermé). Placé à l'avant : plus en arrière, l'échappement (x 195,5) et les retours du capot (x 206) ne laissent pas la place d'un vérin de 12
L_VERIN = float(np.linalg.norm(VERIN_B - VERIN_A))


def _tourne(v, deg): t = math.radians(deg); return np.array([v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t)])


def verrou(t):
    """t de 0 (fermé) à 1 (ouvert) -> bascule du levier en degrés, place du tourillon, angle de l'étrier (degrés depuis +x)"""
    th = LEVIER_OUVERT * G.lisse(t); P = PIVOT_V + _tourne(TOURILLON - PIVOT_V, -th); droit = 90 + math.degrees(math.asin(np.clip((P[0] - BARRE[0]) / L_ETRIER, -1, 1)))      # tant que la barre est dans le crochet, elle monte à la verticale
    return th, P, droit + (ETRIER_OUVERT - droit) * G.lisse(t, .55, 1.0)


def longueur_verin(e): B = G.applique(G.matrice(*G.CHARNIERE_CAPOT, G.angle_capot(e)), G.pt(*VERIN_B)); return float(np.linalg.norm(B - G.pt(*VERIN_A))) * G.IN


_g = lambda p, parent="CHARIOT": dict(anim="capot", parent=parent, origine=tuple(float(q) for q in G.pt(*p)))
GROUPES = {"VERROU_G": _g((PIVOT_V[0], PIVOT_V[1], A_V)), "VERROU_D": _g((-PIVOT_V[0], PIVOT_V[1], A_V)), "ETRIER_G": _g((TOURILLON[0], TOURILLON[1], A_V)), "ETRIER_D": _g((-TOURILLON[0], TOURILLON[1], A_V)), "VERIN_CORPS": _g(VERIN_A), "VERIN_TIGE": _g(VERIN_B)}


def pose(M, e):
    C = M["CHARIOT"]; t = min(max(e["capot"] / FIN_VERROU, 0.0), 1.0); th, P, be = verrou(t); b0 = verrou(0.0)[2]; R = {}
    for n, s in (("G", 1.0), ("D", -1.0)):
        o, q = G.pt(s * PIVOT_V[0], PIVOT_V[1], A_V), G.pt(s * TOURILLON[0], TOURILLON[1], A_V); z = np.array([0.0, 0.0, 1.0])
        R["VERROU_" + n] = C @ G.matrice(o, o + z, -s * th); R["ETRIER_" + n] = C @ G.tra(G.pt(s * P[0], P[1], A_V) - q) @ G.matrice(q, q + z, s * (be - b0))
    A, B = G.pt(*VERIN_A), G.pt(*VERIN_B); B1 = G.applique(G.matrice(*G.CHARNIERE_CAPOT, G.angle_capot(e)), B)
    R["VERIN_CORPS"] = C @ G.vise(A, B, A, B1); R["VERIN_TIGE"] = C @ G.vise(B, A, B1, A); return R


if __name__ == "__main__":
    print("étrier : longueur %.1f mm, angle au repos %.1f deg" % (L_ETRIER, verrou(0)[2]))
    for t in (0, .2, .4, .5, .6, .7, .8, .9, 1):
        th, P, be = verrou(t); T_ = P + L_ETRIER * np.array([math.cos(math.radians(be)), math.sin(math.radians(be))]); print("t %.1f : levier %5.1f deg, tourillon (%.1f, %.1f), barre (%.1f, %.1f)" % (t, th, *P, *T_))
    L = [longueur_verin(dict(capot=c)) for c in np.linspace(0, 1, 21)]; course = L[-1] - L[0]; print("vérin : fermé %.1f mm, ouvert %.1f, course %.1f, longueur fermée - course = %.1f (85 au moins)" % (L[0], L[-1], course, L[0] - course)); assert (np.diff(L) >= -1e-9).all() and L[0] - course > 85
