# -*- coding: utf-8 -*-
"""planches_changees.py -- <ancien fus1.blend> <nouveau> : par planche, ce qui a bouge (sommets, UV). Une planche identique garde ses cuissons, sauf si une piece voisine changee lui fait de l'ombre."""
import bpy, sys, numpy as np, hashlib, collections
A = sys.argv[sys.argv.index("--") + 1:]
def lit(f):
    bpy.ops.wm.open_mainfile(filepath=f); R = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or not len(o.data.polygons): continue
        me = o.data; c = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get("co", c); u = np.empty(2 * len(me.loops), np.float32); l = me.uv_layers.get("UVMap"); l.data.foreach_get("uv", u) if l else u.fill(0)
        R[o.name] = (o.get("atlas", "?"), hashlib.md5(np.round(c, 5).tobytes()).hexdigest(), np.round(u, 5), len(me.polygons))
    return R, {k: bpy.context.scene[k] for k in bpy.context.scene.keys() if k.startswith("ppi_")}
(X, p), (Y, q) = lit(A[0]), lit(A[1]); G = collections.defaultdict(lambda: [0, 0, 0, []])
for n in sorted(set(X) | set(Y)):
    a = (Y.get(n) or X[n])[0]; g = G[a]; g[0] += 1
    if n not in X or n not in Y: g[1] += 1; g[3].append(("+" if n in Y else "-") + n); continue
    f = X[n][1] != Y[n][1]; v = X[n][2].shape != Y[n][2].shape or np.abs(X[n][2] - Y[n][2]).max() > 2e-5; g[1] += f; g[2] += v and not f
    if f: g[3].append(n)
for a in sorted(G): print("PLANCHE", a, "pieces", G[a][0], "forme changee", G[a][1], "UV seule changee", G[a][2], "ppi", p.get("ppi_" + a), q.get("ppi_" + a), G[a][3][:14])
