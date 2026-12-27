# -*- coding: utf-8 -*-
"""Geometrie du poste, en metres dans le repere des modeles (x gauche, y haut, z avant). Tout est lu dans avion/projet/model (jamais modifie)."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.join(ICI, "..", ".."); sys.path[:0] = [os.path.join(RAC, "..", "poste", "outils")]
import numpy as np
from gltf_np import Modele, trs, quat
MOD = os.path.join(RAC, "avion", "projet", "model"); TRAV = os.path.join(ICI, "..", "travail")
OEIL = np.array([12.60, 22.30, -142.56]) * .0254            # oeil du pilote (cameras.cfg : eyepoint)
OEIL = np.array([1.050 * .3048, 1.858 * .3048, -15.484 * .3048 + 1.10])      # le meme, tire des pieds du fichier : (0.32004, 0.56632, -3.61952)


def morceaux(module, lod=0, temps=None, sans=(), seulement=None):
    m = Modele(os.path.join(MOD, "%s_LOD%d.gltf" % (module, lod)))
    for nom, cle, mat, X, I in m.morceaux(temps):
        anc = m.ancetres(cle[0])
        if set(anc) & set(sans) or (seulement and not set(anc) & set(seulement)): continue
        yield nom, mat.get("name", ""), X[I]


def tris(module, **k):
    L = [t for n, m, t in morceaux(module, **k)]; return np.concatenate(L) if L else np.zeros((0, 3, 3))
