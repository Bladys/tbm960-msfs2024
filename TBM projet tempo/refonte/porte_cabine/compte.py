# -*- coding: utf-8 -*-
"""Triangles et sommets reels (position, normale, UV distincts) par piece d'un fichier.  bl compte.py <fichier.blend> [prefixes separes par des virgules]"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); pre = tuple(A[1].split(",")) if len(A) > 1 else ("PC_",); L = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(pre) or o.name.startswith("ETIQUETTE"): continue
    me = o.data; me.calc_loop_triangles(); n = len(me.loops); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); vi = np.empty(n, int); me.loops.foreach_get("vertex_index", vi); P = co.reshape(-1, 3)[vi]; N = np.empty(n * 3); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3)
    uv = np.zeros((n, 2)); 
    if me.uv_layers: q = np.empty(n * 2); me.uv_layers[0].data.foreach_get("uv", q); uv = q.reshape(-1, 2)
    m = me.materials[0].name if me.materials and me.materials[0] else ""; K = np.concatenate([np.round(P / 5e-5), np.round(N / .02), np.round(uv / 1e-4)], 1).astype(np.int64); L.append((o.name, len(me.loop_triangles), len(np.unique(K, axis=0)), o.get("atlas", ""), m))
L.sort(key=lambda x: -x[1]); t, s = sum(x[1] for x in L), sum(x[2] for x in L)
for x in L: print("%-28s %6d tri %6d som %.2f  %s %s" % (x[0], x[1], x[2], x[2] / max(1, x[1]), x[3], x[4]))
print("TOTAL %d pieces %d triangles %d sommets %.3f" % (len(L), t, s, s / t))
