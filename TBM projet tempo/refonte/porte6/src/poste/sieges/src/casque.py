# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src"); import sans_blender, assemblage
"""casque.py (geo.Piece, mm) : casque de vol pendu a sa patere (photo 2206t_03 : contre la paroi, a cote de l'appuie-tete droit). Repere local : origine sous le milieu de l'arceau, la ou il repose sur la patere ; X d'une oreille a l'autre, Y vers le haut, Z vers la paroi."""
import math
import numpy as np
import pieces as P
from geo import Piece, somme, tra, rot
from formes import balaye, souple
from masque import ovale, _anneaux
from quincaillerie import boite, plaque

LX, HY = 78.0, 118.0                                     # demi-ecart des oreilles, hauteur de l'arceau


def arc(a, r=0.0):
    """Ligne de l'arceau : a de -1 a 1 ; r : vers l'exterieur."""
    t = np.asarray(a, float) * math.radians(100); x, y = np.sin(t), np.cos(t); e = (np.abs(x) ** 2.3 + np.abs(y) ** 2.3) ** (-1 / 2.3); return np.stack([x * e * (LX + r), (y * e - 1) * (HY - 40) * np.where(y > 0, 1, 1.25) + y * e * r, 0 * t], -1)


def arceau(m=19):
    """Lame de l'arceau et son coussinet."""
    O = []
    for a0, a1, r0, r1, z, fin, k in ((-1, 1, 5.5, 10.0, 11.0, "noir_satin", m), (-.52, .52, -1.0, 7.0, 15.0, "noir_mat", m - 7)):
        G = []
        for a in np.linspace(a0, a1, k):
            b = 1.0 if fin == "noir_satin" else .45 + .55 * (1 - abs(a / a1) ** 6); i, o = arc(a, r0 + (0 if fin == "noir_satin" else 2.4 * (1 - b))), arc(a, r1); w = z * b; q = [(i, -w + 2), (i, w - 2), (o, w), (o, -w)] if fin == "noir_satin" else [(i, -w * .55), (i, w * .55), ((i + o) / 2, w), (o, w * .8), (o, -w * .8), ((i + o) / 2, -w)]; G.append([p + np.array([0, 0, s]) for p, s in q])
        G = np.array(G)[:, ::-1]; p = P.nappe(G, fin, boucle=True); n = G.shape[1]; d = len(p.v) - n
        for s, rang in ((0, -1), (d, 1)): f = tuple(range(s, s + n))[::rang]; p = p + Piece().ajoute(np.array(p.v)[s:s + n], [tuple(i - s for i in f)], [[(1200 + s + p.v[i][2], p.v[i][1]) for i in f]], fin)
        O.append(p)
    return O


def oreille(sg, n=16):
    """Coque ovale et coussin ; axe de l'oreille : X. sg = -1, 1. Les deux oreilles pendent, un peu ouvertes vers le bas."""
    o = lambda l, h, z: (ovale(l, h, n, 2.3), z); c = _anneaux([o(36, 58, 33), o(50, 74, 31), o(60, 86, 22), o(63, 90, 8), o(60, 87, 1.5)][::-1], "noir_satin"); k = _anneaux([o(58, 84, -17), o(65, 92, -12), o(66, 93, -4), o(59, 86, 2)], "noir_mat"); M = np.array([[0, 0, sg, 0], [0, 1.0, 0, 0], [-sg, 0, 0, 0], [0, 0, 0, 1.0]]); B = tra(sg * (LX - 6), -HY - 26, 0) @ rot("Z", sg * 5.0) @ M; return [(c.T(B), "casque_coque"), (k.T(B), "casque_coussin"), (plaque([(-6, -4), (6, -4), (6, 47), (-6, 47)], 4.0, 1.0, "noir_satin").T(tra(0, 0, 31.6)).T(B), "casque_fourche")]


def tout():
    """[(piece, cle, densite)]"""
    a, b = arceau(); O = [(a, "casque_arceau", .6), (b, "casque_coussinet", .5)]
    for sg in (-1, 1): O += [(p, k, .5) for p, k in oreille(sg)]
    # perche relevee le long de l'arceau : rien ne pend sous les oreilles, l'epaule du siege passe dessous
    O.append((balaye(souple([(-LX - 24, -HY - 40, 0), (-LX - 27, -HY - 14, -9), (-LX - 22, -HY + 16, -18), (-LX - 6, -HY + 40, -23)], 26), 2.3, 6, "noir_satin", lg=1e9), "casque_perche", .6)); O.append((balaye(np.array([(-LX - 9, -HY + 36, -22.6), (-LX - 1, -HY + 45, -23.6), (-LX + 14, -HY + 60, -24.5)]), [5, 7, 6.5], 8, "noir_mat", lg=1e9), "casque_micro", .7))
    return O


if __name__ == "__main__":
    import sans_blender, noyau
    n = 0
    for p, k, d in tout(): t = sum(len(f) - 2 for f in p.f); n += t; print("%-20s %4d" % (k, t))
    print("total", n)
