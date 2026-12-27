# -*- coding: utf-8 -*-
"""Faces que rencontre une droite proche : sommets, normales geometriques et normales de coin. faces_pres.py -- <blend> objet x,y,z [rayon]"""
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); o = bpy.data.objects[a[1]]; c = np.array([float(v) for v in a[2].split(",")]); r = float(a[3]) if len(a) > 3 else .05; IN = .0254; J = np.linalg.inv(K.T2H); B = np.array(o.matrix_world); A = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]); R = J[:3, :3] @ A @ B[:3, :3]; t = J[:3, :3] @ (A @ B[:3, 3]) / IN + J[:3, 3]
me = o.data; P = np.array([v.co for v in me.vertices]) @ R.T / IN + t; N = np.array([n.vector for n in me.corner_normals]) @ R.T; L = []
for f in me.polygons:
    p = P[list(f.vertices)]; u, v = p[1] - p[0], p[2] - p[0]; n = np.cross(u, v); ar = np.linalg.norm(n); n = n / max(ar, 1e-12); w = c - p[0]; h = w @ n; q = w - h * n; M = np.array([[u @ u, u @ v], [u @ v, v @ v]])
    try: x = np.linalg.solve(M, [q @ u, q @ v])
    except Exception: continue
    x = np.clip(x, 0, 1); x = x / max(1, x.sum()); d = np.linalg.norm(p[0] + x[0] * u + x[1] * v - c)
    if d < r: L.append((d, f.index, ar / 2, p, n, N[list(f.loop_indices)]))
for d, i, ar, p, n, k in sorted(L, key=lambda q: q[0]):
    print("PRES %d d %.3f aire %.4f n" % (i, d, ar), np.round(n, 3)); [print("PRES    ", np.round(p[j], 3), "coin", np.round(k[j], 3)) for j in range(3)]
