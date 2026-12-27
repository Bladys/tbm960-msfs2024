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
VRILLE = (72, 86)                                       # la tige, rangee crochet a plat contre la porte, tourne d'un quart de tour pendant qu'elle sort
PALETTE = (0, 8)                                        # les palettes des loquets se dressent avant que la porte parte [E] ; elles restent levees porte ouverte [V] (934), et se recouchent les dernieres
# chemin du bouchon d'huile devisse, en pouces (gauche, haut, nez), avec ses images de debut et de fin ; il remplace celui de cotes_moteur.py.
# Il sort du goulot, monte entre les gaines, passe sous la porte ouverte, redescend devant le compartiment, puis rentre se poser sur le dessus du caisson isole,
# son bord releve appuye contre le collier du tube de prelevement : le pilote ne peut que le deplacer, il garde donc l'inclinaison du goulot (37 degres). Aucune traversee ; jeu de 0,4 in en chemin.
CHEMIN_BOUCHON = [((.388, .739, -.388), (28, 40)), ((-1.23, .46, -.85), (34, 50)), ((.643, 7.674, -.116), (42, 54)), ((20.488, -4.24, -3.519), (49, 68)), ((-.596, -8.741, 4.05), (58, 91)), ((-2.565, -.26, .145), (86, 98))]


class Temps(float):
    """Premiere image d'un mouvement en plusieurs temps. C'est un nombre ordinaire pour qui ne connait que (debut, fin) ; .cles : [(image, part du mouvement faite)], une part peut depasser 1 un instant. Images PAIRES : l'export ecrit une cle toutes les deux images."""
    def __new__(cls, debut, cles):
        t = float.__new__(cls, debut); t.cles = [(float(i), float(p)) for i, p in cles]; return t


def lisse(a, b, x):
    k = getattr(a, "cles", None)
    if k:                                               # plusieurs temps : depart et arrivee en douceur a chacun
        if x <= k[0][0]: return k[0][1]
        for (i, p), (j, q) in zip(k, k[1:]):
            if x <= j: t = (x - i) / (j - i); return p + (q - p) * t * t * (3 - 2 * t)
        return k[-1][1]
    t = min(max((x - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)


def mouvement(d, i):
    """Matrice locale, dans le repere de repos d'une piece mobile (d : une entree de liste()), a l'image i : rotation autour de Z, glissement suivant Z, et quart de tour de la tige rangee (vrille : angle a l'image 0, nul une fois la barre accrochee)."""
    a = math.radians(d["angle"]) * lisse(*d["plage"], i)
    if d.get("vrille"): a += math.radians(d["vrille"]) * (1 - lisse(*d["plage_vrille"], i))
    return Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0, d.get("course", 0) * IN * lisse(*d["plage"], i)))


def pose_etat(d, k):
    """La meme matrice pour un etat du capot : k = 0 ferme, barre rangee ; k = 1 ouvert, barre accrochee (ombres cuites, controles)."""
    return mouvement(d, IMAGES * k)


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
        # la barre se deplie, sort et tourne d'un quart de tour ; le crochet entre droit dans la bouche du gros tube, puis descend dans son trou. A la fermeture, l'inverse : il remonte d'abord, recule, puis la barre se range
        k, e = t["temps"] if "temps" in t else ((), ()); pl, pt_ = ((Temps(TIRANT[0], q), TIRANT[1]) if q else TIRANT for q in (k, e))
        out["TIRANT_" + n] = dict(parent="PORTE_" + n, repos=repere(t["pivot"], t["axe"], (0, 0, 1)), angle=t["angle"], plage=pl, cote=n)
        p = [a + b * 4 for a, b in zip(t["pivot"], t["direction"])]; out["TIGE_" + n] = dict(parent="TIRANT_" + n, repos=repere(p, t["direction"], t["axe"]), angle=0.0, course=t["course"], plage=pt_, cote=n, vrille=t.get("vrille", 0.0), plage_vrille=VRILLE)      # coulisse suivant Z local
        for m, k in t.get("palettes", {}).items():          # palettes des deux loquets de la porte
            out[m + "_" + n] = dict(parent="PORTE_" + n, repos=repere(k["point"], k["axe"], k["vers"]), angle=k["angle"], plage=PALETTE, cote=n)
    return out


def bouchon():
    return repere(P_BOUCHON, D_BOUCHON, (0, 0, 1))


def pose_bouchon(i):
    """Matrice Blender du bouchon a l'image i : quart de tour, puis chemin de sortie."""
    d = sum((np.array(v, float) * lisse(*p, i) for v, p in CHEMIN_BOUCHON), np.zeros(3))
    return Matrix.Translation((VB @ Vector(d)) * IN) @ bouchon() @ Matrix.Rotation(math.radians(TOUR_BOUCHON) * lisse(*VISSE, i), 4, "Z")
