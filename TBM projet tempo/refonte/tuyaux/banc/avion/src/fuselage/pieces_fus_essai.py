# -*- coding: utf-8 -*-
"""Piece d'essai de la refonte (jamais dans l'avion) : un coussin, son jumeau, un encadrement de porte. Sert a verifier les planches S et P, les grains fins, les coutures, les joints et les vis."""
import numpy as np
from geo import *
import rubans as RB

FUS = "FUSELAGE"


def nappe(f, nx, nz, X, Z, fin, dedans=None):
    """surface y = f(x, z) ; dedans : predicat (x, z) des carreaux a garder."""
    x, z = np.linspace(*X, nx + 1), np.linspace(*Z, nz + 1); gx, gz = np.meshgrid(x, z); V = np.stack([gx, f(gx, gz), gz], -1).reshape(-1, 3); F, UV = [], []
    for j in range(nz):
        for i in range(nx):
            if dedans and not dedans((x[i] + x[i + 1]) / 2, (z[j] + z[j + 1]) / 2): continue
            q = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]; F.append([a * (nx + 1) + b for a, b in q]); UV.append([(x[b], z[a]) for a, b in q])
    p = Piece().ajoute(V, F, UV, fin); p.sens = True; return p


def pieces():
    L = []; haut = lambda x, z: 4.0 * np.maximum(1 - np.abs(x / 10.0) ** 5, 0) ** .4 * np.maximum(1 - np.abs(z / 9.0) ** 5, 0) ** .4; centre = lambda x, z: abs(x) < 6 and abs(z) < 5.4
    for k, (dx, jum) in enumerate(((0.0, False), (22.0, True))):
        h = lambda x, z, dx=dx: haut(x - dx, z + 200); s = "_%d" % k
        b = nappe(h, 60, 54, (dx - 10, dx + 10), (-209, -191), "cuir_clair", lambda x, z, dx=dx: not centre(x - dx, z + 200)); c = nappe(lambda x, z: h(x, z) - .02, 40, 36, (dx - 6, dx + 6), (-205.4, -194.6), "cuir_noir")
        for q in (b, c): q.uv = [[(u - dx, v) for u, v in f] for f in q.uv]                                  # jumeau : memes UV de depart
        L.append(dict(p=b, nom="ESSAI_COUSSIN" + s, os_=FUS, libelle="coussin", atlas="S", detail="CUIR", densite=1.0, **(dict(jumeau="ESSAI_COUSSIN_0") if jum else {}))); L.append(dict(p=c, nom="ESSAI_CENTRE" + s, os_=FUS, libelle="centre perfore", atlas="S", detail="CUIR_PERFORE", densite=1.0, **(dict(jumeau="ESSAI_CENTRE_0") if jum else {})))
        t = np.linspace(0, 2 * np.pi, 97)[:-1]; carre = lambda a, b: np.stack([dx + a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .3, 0 * t, -200 + b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .3], 1)
        def pose(P): P = P.copy(); P[:, 1] = h(P[:, 0], P[:, 2]); e = .05; n = np.stack([-(h(P[:, 0] + e, P[:, 2]) - h(P[:, 0] - e, P[:, 2])) / (2 * e), np.ones(len(P)), -(h(P[:, 0], P[:, 2] + e) - h(P[:, 0], P[:, 2] - e)) / (2 * e)], 1); return P, n / np.linalg.norm(n, axis=1, keepdims=True)
        P, N = pose(RB.repartit(carre(6.35, 5.75), .25, True)); L.append(RB.dict_ruban("ESSAI_COUTURE" + s, FUS, RB.ruban(P, N, "couture_lisere", ferme=True, leve=.006), "couture_lisere", "couture"))
        P, N = pose(RB.repartit(carre(8.3, 7.4), .25, True)); L.append(RB.dict_ruban("ESSAI_LISERE" + s, FUS, RB.ruban(P, N, "lisere", RB.plat(20 / 25.4, 4), ferme=True, leve=.012), "lisere", "lisere"))
        P, N = pose(RB.repartit(carre(6.0, 5.4), .4, True)); L.append(RB.dict_ruban("ESSAI_PASSEPOIL" + s, FUS, RB.ruban(P, N, "passepoil_sombre", RB.demi_rond(.075), ferme=True), "passepoil_sombre", "passepoil"))
    # encadrement de porte : tole, joint perfore, vis dorees, charniere, bande antiderapante, sangle
    y0 = -2.0; L.append(dict(p=nappe(lambda x, z: 0 * x + y0, 16, 6, (-14, 36), (-188, -176), "cadre_porte_gris"), nom="ESSAI_CADRE", os_=FUS, libelle="cadre", atlas="P", detail="PEINTURE")); u = np.array([0, 1.0, 0])
    l = lambda z, a=-13, b=35, n=40: np.stack([np.linspace(a, b, n), np.full(n, y0), np.full(n, float(z))], 1)
    L.append(RB.dict_ruban("ESSAI_JOINT", FUS, RB.ruban(l(-186.5), u, "joint_perfore", RB.demi_rond(.50, 10)), "joint_perfore", "joint")); L.append(RB.dict_ruban("ESSAI_VIS", FUS, RB.pastille([(p, u) for p in l(-185, n=14)], "vis_doree"), "vis_doree", "vis"))
    L.append(RB.dict_ruban("ESSAI_CHARNIERE", FUS, RB.ruban(l(-183.4), u, "charniere", RB.bombe(1.2, .10), leve=.01), "charniere", "charniere")); L.append(RB.dict_ruban("ESSAI_ANTI", FUS, RB.ruban(l(-181), u, "antiderapant", leve=.02), "antiderapant", "bande")); L.append(RB.dict_ruban("ESSAI_SANGLE", FUS, RB.ruban(l(-178.6), u, "sangle_sombre", RB.bombe(1.85, .04), leve=.02), "sangle_sombre", "sangle"))
    L.append(dict(p=nappe(lambda x, z: 0 * x - .3, 24, 20, (-14, 36), (-214, -188.2), "moquette"), nom="ESSAI_MOQUETTE", os_=FUS, libelle="moquette", atlas="M")); L.append(dict(p=nappe(lambda x, z: 0 * x + y0, 24, 6, (-14, 36), (-175.8, -168), "composite_noir"), nom="ESSAI_CARBONE", os_=FUS, libelle="carbone", atlas="X"))
    L.append(dict(p=nappe(lambda x, z: 0 * x + 60, 1, 1, (-20, 20), (-220, -180), "cuir_clair"), nom="ESSAI_PLEIN", os_=FUS, libelle="remplit la planche : densite reelle des sieges", atlas="S"))
    L.append(RB.dict_ruban("ESSAI_RIVETS", FUS, RB.ruban(l(-177), u, "rivets", leve=.004), "rivets", "rivets")); return L
