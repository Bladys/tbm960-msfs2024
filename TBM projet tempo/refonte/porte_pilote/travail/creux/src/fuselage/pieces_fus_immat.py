# -*- coding: utf-8 -*-
"""Immatriculation : une surface sur chaque flanc arriere, ou le simulateur ecrit l'immatriculation choisie par le joueur (materiau Registration_Number, panel.cfg [VPainting01]).

Place, hauteur et inclinaison mesurees sur F-HAHF et N330KT (cote gauche) et sur N961PG (cote droit) : lettres de 12 po environ, y 0,2 a 12,8, de a -247 a -301, penchees vers la queue de
0,215 po par pouce des deux cotes [M]. L'inclinaison est donnee par la surface : le texte du simulateur est droit. Sens de lecture de gauche a droite, vu de l'exterieur, de chaque cote.

Seconde place, au pied de la derive (materiau Registration_Number_Derive, [VPainting02]), pour la livree toute noire : lettres droites de 12 po au ras du fuselage, a cheval sur la fente de la
direction, comme sur la photo de l'avion noir [M]. Un film sur la derive, un autre sur la gouverne, qui le suit quand elle tourne ; le meme cadre de 62 x 15,5 po donne la meme taille de lettres que sur les flancs."""
import bpy
import numpy as np
import surface_fuselage as S
from geo import matiere
from mathutils import Vector
from mathutils.bvhtree import BVHTree

IN = .0254; A_AV, A_AR, Y_BAS, Y_HAUT, PENTE, DEHORS = -242.9, -304.9, -1.35, 14.15, .215, .035
D_AV, D_AR, D_BAS, D_HAUT = -303.5, -365.5, 29.35, 44.85                        # cadre de l'image au pied de la derive : lettres de y 31 a 43, centrees a a = -334.5 [M]
DECORS, LIGNES, FEUX = [], [], []


def surface(cote, nu=38, nv=10):
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); y = Y_BAS + v * (Y_HAUT - Y_BAS); a = A_AV + u * (A_AR - A_AV) - PENTE * (y - Y_BAS); P = S.flanc(y.ravel(), a.ravel(), cote, DEHORS)
    k = np.arange(len(P)).reshape(nu + 1, nv + 1); F = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 0]])
    if (n[:, 0] * cote).mean() < 0: F = F[:, ::-1]                                # face vers l'exterieur
    U = np.stack([u.ravel() if cote > 0 else 1 - u.ravel(), v.ravel()], 1); nom = "IMMAT_G" if cote > 0 else "IMMAT_D"
    me = bpy.data.meshes.new(nom); me.from_pydata((np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * IN).tolist(), [], F.tolist()); q = me.uv_layers.new(name="UVMap"); q.data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel()); me.materials.append(matiere("autocollant_blanc")); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o["normales"] = "champ"; o["ouvert"] = 1; return o      # ouvert : film pose sur la peau, son bord libre est voulu


def film_derive(cote, mobile, nu=30, nv=9):
    """partie fixe ou gouverne. Les points sont pris sur les toles memes, par lancer de rayons ; o["cadre"] dit quelle part de l'image couvre ce film."""
    import pieces_fus_empennage as E
    if not hasattr(film_derive, "toles"): film_derive.toles = {m: BVHTree.FromPolygons(np.vstack([q.v for q in L]).tolist(), [tuple(int(i) + d for i in f) for q, d in zip(L, np.r_[0, np.cumsum([len(q.v) for q in L])]) for f in q.f]) for m, L in ((0, [E.derive(), E.arete_dorsale()]), (1, [E.direction()]))}
    T = film_derive.toles[mobile]; f_ = lambda y: E.fente(y); y = np.linspace(30.75, 43.40, nv + 1); a0, a1 = (f_(y) - .62, np.maximum(-359.9, E.ligne_tab_dir(y) + .6)) if mobile else (np.full(nv + 1, -308.4), f_(y) + .10)
    P = np.zeros((nu + 1, nv + 1, 3)); U = np.zeros((nu + 1, nv + 1, 2))
    for i, t in enumerate(np.linspace(0, 1, nu + 1)):
        for j in range(nv + 1):
            a = a0[j] + t * (a1[j] - a0[j]); q, n, _, _ = T.ray_cast(Vector((cote * 14.0, y[j], a)), Vector((-cote, 0, 0))); assert q is not None, ("film hors de la tole", cote, mobile, y[j], a); n = n if n.x * cote > 0 else -n; P[i, j] = np.array(q) + DEHORS * np.array(n); U[i, j] = (a - D_AV) / (D_AR - D_AV), (y[j] - D_BAS) / (D_HAUT - D_BAS)
    if cote < 0: U[..., 0] = 1 - U[..., 0]
    k = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); F = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); P, U = P.reshape(-1, 3), U.reshape(-1, 2); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 0]])
    if (n[:, 0] * cote).mean() < 0: F = F[:, ::-1]
    nom = "IMMAT_%s_%s" % ("GOUVERNE" if mobile else "DERIVE", "G" if cote > 0 else "D"); me = bpy.data.meshes.new(nom); me.from_pydata((np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * IN).tolist(), [], F.tolist()); q = me.uv_layers.new(name="UVMap"); q.data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel()); me.materials.append(matiere("autocollant_blanc")); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o["normales"] = "champ"; o["ouvert"] = 1; o["cadre"] = [float(x) for x in (*U.min(0), *U.max(0))]; return o


def pieces():
    return [dict(p=surface(c), nom=n, os_="FUSELAGE", libelle="Immatriculation, côté " + t, ref="M F-HAHF, N330KT, N961PG", eclate=(c * 8.0, 0, 0), atlas="I", densite=1.0, coupe=0, niv=3) for c, n, t in ((1, "IMMAT_G", "gauche"), (-1, "IMMAT_D", "droit"))] + [
        dict(p=film_derive(c, m), nom="IMMAT_%s_%s" % (q, k), os_=g, libelle="Immatriculation %s, côté %s (livrée toute noire)" % (l, t), ref="M photo de l'avion noir", eclate=(c * 8.0, 0, 0), atlas="J", densite=1.0, coupe=0, niv=3)
        for m, q, g, l in ((0, "DERIVE", "FUSELAGE", "sur la dérive"), (1, "GOUVERNE", "QUEUE_DIRECTION", "sur la gouverne")) for c, k, t in ((1, "G", "gauche"), (-1, "D", "droit"))]
