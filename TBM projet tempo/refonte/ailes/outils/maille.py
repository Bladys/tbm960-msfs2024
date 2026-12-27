# -*- coding: utf-8 -*-
"""Controle d'une maille : angle entre faces voisines, triangles en aiguille, ecart des normales. bl maille.py -- <mod_x.blend ou ens.blend> [debut de nom, ...]"""
import bpy, sys, math
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); pre = tuple(A[1].split(",")) if len(A) > 1 else ("AILE_",)
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(pre)), key=lambda o: o.name):
    me = o.data; me.calc_loop_triangles(); V = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) * 1000; T = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); L = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("loops", L); N = np.zeros(3 * len(me.loops)); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3)
    q = V[T]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); a2 = np.linalg.norm(n, axis=1); n = n / np.maximum(a2, 1e-12)[:, None]; l = np.linalg.norm(q - np.roll(q, 1, 1), axis=2).max(1); h = a2 / np.maximum(l, 1e-9)
    E = {}
    for i, t in enumerate(T.tolist()):
        for k in range(3): a, b = t[k], t[(k + 1) % 3]; E.setdefault((min(a, b), max(a, b)), []).append(i)
    ang = np.array([math.degrees(math.acos(max(-1, min(1, float(n[f[0]] @ n[f[1]]))))) for f in E.values() if len(f) == 2]); ang = ang if len(ang) else np.zeros(1); doux = ang[ang < 30]; e = np.degrees(np.arccos(np.clip((N[L.reshape(-1, 3)] * n[:, None]).sum(2), -1, 1))).max(1)
    print("%-26s %5d tri ; angle entre faces : 95 %% %.1f, max %.1f (aretes vives %d) ; hauteur du triangle : min %.2f mm, sous 1 mm %d ; normale/face max doux %.1f" % (o.name, len(T), np.percentile(doux, 95), doux.max(), (ang >= 30).sum(), h.min(), (h < 1).sum(), np.percentile(e, 95)))
