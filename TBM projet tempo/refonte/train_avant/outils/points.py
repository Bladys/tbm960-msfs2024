# -*- coding: utf-8 -*-
"""Points par triangle de chaque piece d'un fichier du train, comme les comptera le jeu : un point = une position, une normale et une place dans l'image.
bl points.py <fichier.blend> [n premieres pieces]"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); N = int(A[1]) if len(A) > 1 else 45
def u(*C): return len(np.unique(np.concatenate(C, 1), axis=0))
R, G = [], {}
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons) or o.name.startswith("CACHE_") or "os" not in o: continue
    me = o.data; me.calc_loop_triangles(); t = len(me.loop_triangles); n = len(me.loops); vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi); c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); p = np.round(c.reshape(-1, 3)[vi] * 1e6).astype(np.int64); q = np.empty(3 * n, np.float32); me.corner_normals.foreach_get("vector", q); q = np.round(q.reshape(-1, 3) * 100).astype(np.int64); w = np.empty(2 * n, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", w); w = np.round(w.reshape(-1, 2) * 16384).astype(np.int64)
    r = (u(p, q, w), t, u(p), u(p, q), u(p, w), o.name, o["os"]); R.append(r); g = G.setdefault(o["os"], [0] * 5)
    for i in range(5): g[i] += r[i]
S = np.sum([list(g) for g in G.values()], 0); print("TOTAL points %d triangles %d = %.2f ; lieux %.2f ; aretes dures %.2f ; coupures d'image %.2f" % (S[0], S[1], S[0] / S[1], S[2] / S[1], S[3] / S[1], S[4] / S[1]))
for k, g in sorted(G.items(), key=lambda e: -e[1][0]): print("  %-18s %6d points %6d tri = %.2f (lieux %.2f, dures %.2f, image %.2f)" % (k, g[0], g[1], g[0] / g[1], g[2] / g[1], g[3] / g[1], g[4] / g[1]))
print("pieces, par points en trop (au-dela de 0,60 par triangle)")
for r in sorted(R, key=lambda r: -(r[0] - .6 * r[1]))[:N]: print("  %-28s %6d points %6d tri = %.2f (lieux %.2f, dures %.2f, image %.2f)" % (r[5], r[0], r[1], r[0] / r[1], r[2] / r[1], r[3] / r[1], r[4] / r[1]))
