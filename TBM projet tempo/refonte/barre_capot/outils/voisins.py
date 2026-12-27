# -*- coding: utf-8 -*-
"""bl voisins.py <blend> <bras: haut|bas|noeud|sol> <cote 1|-1> <rayon> [exclus,...] : pieces du compartiment qui passent a moins de <rayon> pouces de l'axe d'un bras, par station."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "avion", "src"))
import bpy, numpy as np
import pieces_bati as B
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); q = B._struts(int(a[2]))[a[1]]; A, E = np.array(q[0], float), np.array(q[1], float); u = (E - A) / np.linalg.norm(E - A); L = np.linalg.norm(E - A); R = float(a[3]); ex = tuple(a[4].split(",")) if len(a) > 4 else ()
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(ex or ("\0",)): continue
    M = np.array(o.matrix_world); X = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", X); X = X.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; X = np.c_[X[:, 0], X[:, 2], -X[:, 1]] / .0254
    t = (X - A) @ u; d = np.linalg.norm(X - A - np.outer(t, u), axis=1); k = (t > 0) & (t < L) & (d < R)
    if k.any(): s = -3.85 - X[k][:, 2]; print("  %-28s %6d sommets, s %5.1f a %5.1f, distance mini %.2f" % (o.name, k.sum(), s.min(), s.max(), d[k].min()))
