# -*- coding: utf-8 -*-
"""d'ou viennent les sommets doubles : bl coutures.py x.blend prefixe -> par objet : positions, +normales, +uv"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith(tuple(a[1].split(","))): continue
    m = o.data; n = len(m.loops); co = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", co); vi = np.zeros(n, int); m.loops.foreach_get("vertex_index", vi); P = np.round(co.reshape(-1, 3)[vi] * 1e6).astype(np.int64); N = np.zeros(n * 3); m.corner_normals.foreach_get("vector", N); N = np.round(N.reshape(-1, 3) * 500).astype(np.int64); u = np.zeros(n * 2); m.uv_layers["UVMap"].data.foreach_get("uv", u); U = np.round(u.reshape(-1, 2) * 2000).astype(np.int64)
    k = lambda *q: len(np.unique(np.concatenate(q, 1), axis=0)); t = sum(len(f.vertices) - 2 for f in m.polygons); print("%-28s tri %5d  pos %5d  +nor %5d  +uv %5d" % (o.name, t, k(P), k(P, N), k(P, N, U)))
