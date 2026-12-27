# -*- coding: utf-8 -*-
"""Cales de roue : blocs de caoutchouc nervures, rubans reflechissants, rondelles et cordes nouees."""
from geo import *
import formes as f, numpy as np, math
import cotes_cales as G

IN = G.IN
NOM = dict(AV="roue avant", PR="roue principale")


def bloc():
    """bloc dans son repere : x le long de la cale, y vers le haut, u (= a) en travers"""
    u, z, r = (v / IN for v in G.TROU); C = [tuple(p) for p in G.profil()]; h = cercle(u, z, r, 26); L = G.LONG / IN; ch = .035; p = f.bloc(C, -L / 2, L / 2, ch, "cale_caoutchouc", bas=ch, trous=[h])
    M = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float); return p.T(M)                                 # (u, z, x) -> (x, z, u) : T retourne les faces si la matrice est un miroir


def ruban(cote):
    """ruban colle au fond du creux d'un flanc ; cote = +1 ou -1 (signe de u)"""
    e = .012; l, h = (G.LONG - 3.0) / IN, 25.0 / IN; p = f.bloc(f.rect(l, h, .03), 0.0, e, .004, "ruban_reflechissant"); t, n = G._t * [cote, 1], G._n * [cote, 1]; c = np.array([G.CREUX[0] * cote, G.CREUX[1]]) / IN + n * .002; X = np.array([cote, 0, 0.0]); Y = np.array([0, -t[1], -t[0]]); Z = np.array([0, n[1], n[0]])
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, Z, (0, c[1], c[0]); assert np.linalg.det(M[:3, :3]) > .99, cote; return p.T(M)


def rondelle():
    r = G.D_RONDELLE / 2; e = G.EP_RONDELLE; p = revolution([(0, .42), (0, r - .02), (.02, r), (e - .02, r), (e, r - .02), (e, .42)], 32, "acier_galva", ferme=True); return p.T(f.repere((-G.LONG / IN / 2 - e - .004, G.TROU[1] / IN, 0), (1, 0, 0)))


def brin(P, phase=0.0, n=7):
    return lisse(somme([f.balaye(Q, G.R_TORON * 1.045, n, "corde_noire" if c == "n" else "corde_jaune", lg=9.0) for Q, c in G.torons(P, phase)]), 75)      # sept cotes : arrondis a l'ombrage


def pieces():
    L = []
    for cle in ("PR", "AV"):
        dit = NOM[cle]; s = "_AV" if cle == "AV" else ""; k = "CALE_%s_" % cle
        for b, ou, d in ((1, "AVANT", 1), (-1, "ARRIERE", -1)):
            M = G.place(cle, b); de = "devant" if b > 0 else "derrière"
            L.append(dict(p=bloc().T(M), nom=k + "BLOC_" + ou, os_="SOL", libelle="Cale en caoutchouc posée %s la %s : empêche l'avion de rouler" % (de, dit), ref="[M] [D] Tarmac Equipements 950150, 300 x 130 mm", eclate=(0, 0, 8 * d), atlas="P", densite=.85))
            L.append(dict(p=(ruban(1) + ruban(-1)).T(M), nom=k + "RUBAN_" + ou, os_="SOL", libelle="Rubans réfléchissants : la cale se voit de nuit dans les phares", ref="[M] [P]", eclate=(0, 6, 8 * d), atlas="P", densite=.8, niv=0))
            L.append(dict(p=rondelle().T(M), nom=k + "RONDELLE_" + ou, os_="SOL", libelle="Rondelle : retient le nœud de la corde au bout du trou", ref="[E]", eclate=(-6, 0, 8 * d), atlas="P", densite=.8, niv=2))
        A, C, B = G.corde(cle); lg = float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum())
        L.append(dict(p=lisse(brin(C, .4) + brin(A, 1.3, 9) + brin(B, 2.6, 9), 75), nom=k + "CORDE", os_="SOL", libelle="Corde torsadée à trois torons, nouée aux deux bouts : relie les deux cales et sert à les retirer d'un geste", ref="[M] diamètre 16 mm [P]", eclate=(8, 0, 0), atlas="P", densite=1.75, niv=0)); print("corde %s : %.0f mm entre les deux cales" % (cle, lg * IN))
    return L


def _decors():
    R = []; un = "cale_pr_nid_0"
    for cle in ("PR", "AV"):
        for b, ou in ((1, "AVANT"), (-1, "ARRIERE")):
            M = G.place(cle, b)
            for c in (1, -1):
                t, n = G._t * [c, 1], G._n * [c, 1]; o = np.array([G.CREUX[0] * c, G.CREUX[1]]) / IN + n * .014; R.append(dict(nom="cale_%s_nid_%d" % (cle.lower(), len(R) % 4), sur="CALE_%s_RUBAN_%s" % (cle, ou), o=tuple(G.applique(M, (0, o[1], o[0]))), n=tuple(M[:3, :3] @ [0, n[1], n[0]]), x=tuple(M[:3, :3] @ [c, 0, 0]), l=(G.LONG - 4.0) / IN, h=24.4 / IN, forme="rect", plat="mediane", libelle="Nid d'abeille du ruban réfléchissant", ref="[P]"))
                if len(R) > 1: R[-1]["image"] = un
    return R


DECORS = _decors()
LIGNES = []
FEUX = []
