# -*- coding: utf-8 -*-
"""Controle de l'assemblage : l'helice tourne a plusieurs calages, on mesure la distance entre les pieces tournantes et les pieces fixes.
blender --background --python verifier_assemblage.py -- <dossier du projet>"""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes as C

IN = .0254; bpy.ops.wm.open_mainfile(filepath=os.path.join(sys.argv[-1], "TBM960_ENSEMBLE.blend")); SC = bpy.context.scene


def maillage(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    M = np.array(e.matrix_world); c = (c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / IN; e.to_mesh_clear(); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1), t.reshape(-1, 3)          # x gauche, y haut, z vers le nez


for c in bpy.data.collections:
    c.hide_viewport = c.hide_render = False
axe = bpy.data.objects["AXE_HELICE"]; tourne = {o.name for o in axe.children_recursive if o.type == "MESH"}; dg = bpy.context.evaluated_depsgraph_get(); V, F, N, n = [], [], [], 0
for o in bpy.data.objects:
    if o.type == "MESH" and o.name not in tourne:
        c, t = maillage(o, dg); t = t[(c[t][:, :, 2] > -14).any(1)]
        if len(t):
            V.append(c); F.append(t + n); N += [o.name] * len(t); n += len(c)
T = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist()); print("ASSEMBLAGE pieces fixes proches de l'helice :", sorted(set(N)))
rng = np.random.default_rng(3); bilan = {}; K_ = C.calage(); R_, t_ = K_[:3, :3], K_[:3, 3]                         # l'helice tourne autour de son axe incline
for beta in (C.BETA_INVERSION if hasattr(C, "BETA_INVERSION") else -9.3, 0., C.BETA_PETIT_PAS, 38.4, 60., C.BETA_DRAPEAU if hasattr(C, "BETA_DRAPEAU") else 86.1):
    f = 90 - beta; SC.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); dg = bpy.context.evaluated_depsgraph_get()
    for nom in sorted(tourne):
        c, t = maillage(bpy.data.objects[nom], dg); q = c[c[:, 2] < 1.5]                                                     # seules les parties arriere peuvent approcher le capot
        if not len(q):
            continue
        if len(q) > 1500:
            q = q[np.argsort(q[:, 2])[:900].tolist() + rng.choice(len(q), 600, replace=False).tolist()]
        q = (q - t_) @ R_
        for a in np.radians(np.arange(0, 360, 12 if len(q) < 400 else 24)):
            r = q @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ R_.T + t_
            for p in r:
                h = T.find_nearest(Vector(p), 6)
                if h[0] is not None and h[3] < bilan.get(nom, (9,))[0]:
                    bilan[nom] = (h[3], N[h[2]], beta, [round(float(x), 2) for x in p])
for nom, b in sorted(bilan.items(), key=lambda x: x[1][0])[:26]:
    print("ASSEMBLAGE %-22s a %.2f pouce de %-20s calage %5.1f  point %s" % (nom, *b))
