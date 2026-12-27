# -*- coding: utf-8 -*-
"""Immatriculation : une surface sur chaque flanc arriere, ou le simulateur ecrit l'immatriculation choisie par le joueur (materiau Registration_Number, panel.cfg [VPainting01]).

Place, hauteur et inclinaison mesurees sur F-HAHF et N330KT (cote gauche) et sur N961PG (cote droit) : lettres de 12 po environ, y 0,2 a 12,8, de a -247 a -301, penchees vers la queue de
0,215 po par pouce des deux cotes [M]. L'inclinaison est donnee par la surface : le texte du simulateur est droit. Sens de lecture de gauche a droite, vu de l'exterieur, de chaque cote."""
import bpy
import numpy as np
import surface_fuselage as S
from geo import matiere

IN = .0254; A_AV, A_AR, Y_BAS, Y_HAUT, PENTE, DEHORS = -242.9, -304.9, -1.35, 14.15, .215, .035
DECORS, LIGNES, FEUX = [], [], []


def surface(cote, nu=38, nv=10):
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); y = Y_BAS + v * (Y_HAUT - Y_BAS); a = A_AV + u * (A_AR - A_AV) - PENTE * (y - Y_BAS); P = S.flanc(y.ravel(), a.ravel(), cote, DEHORS)
    k = np.arange(len(P)).reshape(nu + 1, nv + 1); F = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 0]])
    if (n[:, 0] * cote).mean() < 0: F = F[:, ::-1]                                # face vers l'exterieur
    U = np.stack([u.ravel() if cote > 0 else 1 - u.ravel(), v.ravel()], 1); nom = "IMMAT_G" if cote > 0 else "IMMAT_D"
    me = bpy.data.meshes.new(nom); me.from_pydata((np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * IN).tolist(), [], F.tolist()); q = me.uv_layers.new(name="UVMap"); q.data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel()); me.materials.append(matiere("autocollant_blanc")); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o["normales"] = "champ"; o["ouvert"] = 1; return o      # ouvert : film pose sur la peau, son bord libre est voulu


def pieces():
    return [dict(p=surface(c), nom=n, os_="FUSELAGE", libelle="Immatriculation, côté " + t, ref="M F-HAHF, N330KT, N961PG", eclate=(c * 8.0, 0, 0), atlas="I", densite=1.0, coupe=0, niv=3) for c, n, t in ((1, "IMMAT_G", "gauche"), (-1, "IMMAT_D", "droit"))]
