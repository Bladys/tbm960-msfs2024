# -*- coding: utf-8 -*-
"""Essai : alleger tout un module d'un coup (Blender, DECIMATE par effondrement), pieces soudees ou non ; ecart mesure en millimetres dans les deux sens.
blender --background --python essai_allege.py -- <geo.npz> <inventaire.json> <module>"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from modules_essai import module
G, INV, MODU = sys.argv[sys.argv.index("--") + 1:][:3]
g = np.load(G); P, C, Q, vu, noms = [g[k] for k in ("P", "C", "Q", "vu", "noms")]; I = json.load(open(INV, encoding="utf-8")); PI = I["pieces"]
ok = np.array([module(n, I) == MODU and PI[n]["props"]["atlas"] not in "EVLIJ" for n in noms]); s = vu & ok[Q]; T = C[s]; q = Q[s]; u, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3); V = P[u]; print(MODU, "triangles", len(T), "sommets", len(V))
def points(V, T, n, rng):
    X = V[T]; a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); k = rng.choice(len(T), n, p=a / a.sum()); r = rng.random((n, 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; return X[k, 0] + r[:, :1] * (X[k, 1] - X[k, 0]) + r[:, 1:] * (X[k, 2] - X[k, 0])
def ecart(A, B, rng, n=20000):
    t = BVHTree.FromPolygons(B[0].tolist(), B[1].tolist()); return np.array([t.find_nearest(Vector(p))[3] for p in points(*A, n, rng)]) * 1000
for soude in (0, 1):
    W, F = V, T
    if soude: r = np.unique(np.round(V / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); W, F = V[r[1]], r[2].reshape(-1)[T]
    bon = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F = F[bon]
    for part in (.5, .18, .05, .01):
        t0 = time.time(); me = bpy.data.meshes.new("m"); me.from_pydata(W.tolist(), [], F.tolist()); me.update(); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new("d", "DECIMATE"); d.ratio = part * len(T) / len(F); d.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m2.calc_loop_triangles()
        a = np.zeros(len(m2.vertices) * 3, np.float32); m2.vertices.foreach_get("co", a); b = np.zeros(len(m2.loop_triangles) * 3, np.int32); m2.loop_triangles.foreach_get("vertices", b); A, B = a.reshape(-1, 3).astype(float), b.reshape(-1, 3); t1 = time.time(); rng = np.random.default_rng(1)
        e1, e2 = ecart((V, T), (A, B), rng), ecart((A, B), (V, T), rng); print("soude %d part %.2f : %6d triangles %6d sommets, %.1f s | ecart mm original vers allege : moyen %.3f 90%% %.3f 99%% %.2f 99,9%% %.2f maxi %.1f | retour : 99%% %.2f 99,9%% %.2f maxi %.1f" % (soude, part, len(B), len(A), t1 - t0, e1.mean(), *np.percentile(e1, (90, 99, 99.9, 100)), *np.percentile(e2, (99, 99.9, 100))), flush=True); bpy.data.objects.remove(o)
