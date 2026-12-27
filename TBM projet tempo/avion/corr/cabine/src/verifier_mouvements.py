# -*- coding: utf-8 -*-
"""Controle du bouchon d'huile, portes ouvertes : a chaque image de son animation, distance a la piece la plus proche.
blender --background --python verifier_mouvements.py -- <dossier du projet>"""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import articulations as AR

bpy.ops.wm.open_mainfile(filepath=os.path.join(sys.argv[-1], "TBM960_MOTEUR.blend")); C = bpy.data.objects["COMMANDES"]; C["PORTE_GAUCHE"] = C["PORTE_DROITE"] = 100.0; C.update_tag(); bpy.context.view_layer.update(); IN = AR.IN


def sommets(o):
    c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); M = np.array(o.matrix_world); return c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


b = bpy.data.objects["BOUCHON_HUILE"]; L = [np.array(M) for M in (AR.pose_bouchon(i) for i in range(AR.IMAGES + 1))]; Q = sommets(b); R = np.linalg.inv(L[0]); V, F, N, n = [], [], [], 0
for o in bpy.data.objects:
    if o.type == "MESH" and o.name not in ("BOUCHON_HUILE", "GOULOTTE_HUILE"):
        o.data.calc_loop_triangles(); t = np.zeros(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t); V.append(sommets(o)); F.append(t.reshape(-1, 3) + n); N += [o.name] * (len(t) // 3); n += len(V[-1])
T = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist()); pire = (9, "", 0); fini = None
for i, M in enumerate(L):
    m = (9, "")
    for p in Q @ (M @ R)[:3, :3].T + (M @ R)[:3, 3]:
        r = T.find_nearest(Vector(p), 3 * IN)
        if r[0] is not None and r[3] / IN < m[0]:
            m = (r[3] / IN, N[r[2]])
    if i % 10 == 0 or 40 < i < 62 and i % 2 == 0:
        print("MOUVEMENT image %3d : %.2f pouce de %s" % (i, *m))
    if i > 41:
        pire = min(pire, (*m, i))
print("MOUVEMENT RESULTAT : apres la goulotte, jamais plus pres que %.2f pouce (%s, image %d) :" % pire, "libre" if pire[0] > .2 else "TROP PRES")
