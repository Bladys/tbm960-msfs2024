# -*- coding: utf-8 -*-
"""profil d'une piece : plus grand x (et plus petit) par tranche de a, a plusieurs hauteurs y : coupe.py -- fichier.blend piece etat y0:y1:pas a0:a1:pas"""
import sys
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.dont_write_bytecode = True; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; et = K.lit(A[2].replace("=", ":")) if A[2] != "repos" else {}; m = K.etat(**et)[o["os"]]
ys = np.arange(*map(float, A[3].split(":"))); ab = np.arange(*map(float, A[4].split(":"))); pas = ab[1] - ab[0]
me = o.data; me.calc_loop_triangles(); w = np.array(o.matrix_world); v = np.array([q.co[:] for q in me.vertices]) @ w[:3, :3].T + w[:3, 3]; c = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / .0254; c = c @ m[:3, :3].T + m[:3, 3]; t = np.array([q.vertices[:] for q in me.loop_triangles]); X = c[t]
print("            a : " + " ".join("%11.2f" % a for a in ab))
for y in ys:
    P = []
    for i, j in ((0, 1), (1, 2), (2, 0)): p, q = X[:, i], X[:, j]; s = (p[:, 1] - y) * (q[:, 1] - y) < 0; r = (y - p[s, 1]) / (q[s, 1] - p[s, 1]); P.append(np.where(s)[0]); P.append(p[s] + r[:, None] * (q[s] - p[s]))
    k = np.concatenate(P[0::2]); z = np.concatenate(P[1::2]); S = {}
    for a, b in zip(k, z): S.setdefault(a, []).append(b)
    L = [np.linspace(s[0], s[1], 9) for s in S.values() if len(s) == 2]; L = np.concatenate(L) if L else np.zeros((0, 3)); print("y %7.2f x  : " % y + " ".join("%11s" % ("" if not (u := np.abs(L[:, 2] - a) < pas / 2).any() else "%.2f/%.2f" % (L[u, 0].min(), L[u, 0].max())) for a in ab))
