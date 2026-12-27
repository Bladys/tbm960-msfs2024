# -*- coding: utf-8 -*-
"""Ombre de contact ecrite dans la couleur des sommets, pour les pieces a matiere repetee (moquette, carbone) qui n'ont pas de planche cuite. Le simulateur multiplie la couleur par celle du sommet.
La piece doit avoir assez de sommets la ou l'ombre tombe : un carreau de 2 a 4 pouces suffit pour un plancher."""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
IN = .0254


def pose(objs, portee=14.0, rayons=96, plancher=.22):
    """portee en pouces : une paroi plus lointaine ne fait pas d'ombre."""
    V, F, k = [], [], 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.get("atlas") in ("E", "U", "V", "I", "J", "H", "N"): continue
        c = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); V += c.tolist(); F += [tuple(i + k for i in p.vertices) for p in o.data.polygons]; k += len(c)
    t = BVHTree.FromPolygons(V, F); i = np.arange(rayons) + .5; z = np.sqrt(1 - i / rayons); r = np.sqrt(i / rayons); a = np.pi * (1 + 5 ** .5) * i; D = np.stack([r * np.cos(a), r * np.sin(a), z], 1)      # demi-sphere ponderee par le cosinus
    for o in objs:
        me = o.data; c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); n = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("normal", n); n = n.reshape(-1, 3); O = np.ones(len(c))
        for j, (p, q) in enumerate(zip(c, n)):
            x = np.cross(q, (0, 0, 1) if abs(q[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); R = D @ np.stack([x, np.cross(q, x), q]); s = 0.0; b = Vector(p + q * 8e-5)
            for d in R:
                h = t.ray_cast(b, Vector(d), portee * IN)[3]; s += 1.0 if h is None else (h / (portee * IN)) ** .6
            O[j] = plancher + (1 - plancher) * s / rayons
        vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); C = np.ones((len(vi), 4), np.float32); C[:, :3] = O[vi][:, None]; me.color_attributes["Color"].data.foreach_set("color", C.ravel()); print("  ombre des sommets : %s, %d sommets, de %.2f a %.2f" % (o.name, len(O), O.min(), O.max()))
