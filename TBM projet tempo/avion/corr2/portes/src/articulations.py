# -*- coding: utf-8 -*-
"""Pieces mobiles du moteur et du capot : portes, tirants, bouchon d'huile. Reperes d'articulation et lois de mouvement.
Un repere d'articulation a son axe Z sur l'axe de rotation ; la rotation se fait en Z local (ordre d'Euler ZYX)."""
import math, json
import numpy as np
from mathutils import Vector, Matrix
from formes import pe, norme
from cotes_moteur import VISSE, TOUR_BOUCHON

IN = .0254
VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))         # repere helice (x, y, z = nez) -> Blender
D_BOUCHON = norme((.42, .80, -.42)); P_BOUCHON = np.array(pe(3.55, 5.55, 57.8)) + D_BOUCHON * 1.66      # centre du bouchon d'huile, axe de vissage
IMAGES = 100                                            # duree des animations, a 30 images par seconde
PORTE, TIRANT = (4, 70), (70, 98)                       # images de debut et de fin : la porte s'ouvre, puis le tirant se deplie et s'allonge
# chemin du bouchon d'huile devisse, en pouces (gauche, haut, nez), avec ses images de debut et de fin ; il remplace celui de cotes_moteur.py.
# Il sort du goulot, monte entre les gaines, passe sous la porte ouverte, redescend devant le compartiment, puis rentre se poser sur le dessus du caisson isole,
# son bord releve appuye contre le collier du tube de prelevement : le pilote ne peut que le deplacer, il garde donc l'inclinaison du goulot (37 degres). Aucune traversee ; jeu de 0,4 in en chemin.
CHEMIN_BOUCHON = [((.388, .739, -.388), (28, 40)), ((-1.23, .46, -.85), (34, 50)), ((.643, 7.674, -.116), (42, 54)), ((20.488, -4.24, -3.519), (49, 68)), ((-.596, -8.741, 4.05), (58, 91)), ((-2.565, -.26, .145), (86, 98))]


def lisse(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)


def repere(point, axe, vers=(0, 1, 0)):
    """Matrice Blender : origine au point, Z suivant l'axe."""
    z = (VB @ Vector(axe)).normalized(); x = VB @ Vector(vers); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = (VB @ Vector(point)) * IN; return m


def liste(portes_json):
    """Articulations : nom, parent, matrice de repos, angle en degres, plage d'images."""
    D = json.loads(portes_json); out = {}
    for c in (1, -1):
        d = D[str(c)]; n = "G" if c > 0 else "D"; t = d["tirant"]
        out["PORTE_" + n] = dict(parent=None, repos=repere(d["point"], d["axe"], (c, 0, 0)), angle=-c * d["angle"], plage=PORTE, cote=n)
        out["TIRANT_" + n] = dict(parent="PORTE_" + n, repos=repere(t["pivot"], t["axe"], (0, 0, 1)), angle=t["angle"], plage=TIRANT, cote=n)
        p = [a + b * 4 for a, b in zip(t["pivot"], t["direction"])]; out["TIGE_" + n] = dict(parent="TIRANT_" + n, repos=repere(p, t["direction"], t["axe"]), angle=0.0, course=t["course"], plage=TIRANT, cote=n)      # coulisse suivant Z local
    return out


def bouchon():
    return repere(P_BOUCHON, D_BOUCHON, (0, 0, 1))


def pose_bouchon(i):
    """Matrice Blender du bouchon a l'image i : quart de tour, puis chemin de sortie."""
    d = sum((np.array(v, float) * lisse(*p, i) for v, p in CHEMIN_BOUCHON), np.zeros(3))
    return Matrix.Translation((VB @ Vector(d)) * IN) @ bouchon() @ Matrix.Rotation(math.radians(TOUR_BOUCHON) * lisse(*VISSE, i), 4, "Z")
