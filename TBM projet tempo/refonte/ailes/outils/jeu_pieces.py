# -*- coding: utf-8 -*-
"""bl jeu_pieces.py -- <ensemble.blend> A B [C D …] : jeu et marche (mm) entre les bords libres de deux peaux, le long du bord de A."""
import sys, numpy as np, bpy
from collections import Counter
from mathutils.kdtree import KDTree
class cKDTree:                                                                       # Blender n'a pas scipy
    def __init__(s, P):
        s.k = KDTree(len(P)); [s.k.insert(p, i) for i, p in enumerate(P)]; s.k.balance()
    def query(s, M): r = [s.k.find(m) for m in M]; return np.array([x[2] for x in r]), np.array([x[1] for x in r])
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def bord(n):
    o = bpy.data.objects[n]; me = o.data; V = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices]); u, i = np.unique(np.round(V, 5), axis=0, return_inverse=True); i = i.ravel(); c = Counter(); N = {}
    for p in me.polygons:
        f = [int(i[k]) for k in p.vertices]
        for a, b in zip(f, f[1:] + f[:1]): e = (min(a, b), max(a, b)); c[e] += 1; N[e] = np.array(p.normal)
    E = [e for e, k in c.items() if k == 1 and e[0] != e[1]]; return u[np.array(E)], np.array([N[e] for e in E])
for a, b in zip(A[1::2], A[2::2]):
    (X, NX), (Y, _) = bord(a), bord(b); t = np.linspace(0, 1, 30)[:, None, None]; Q = (Y[:, 0][None] * (1 - t) + Y[:, 1][None] * t).reshape(-1, 3); m = X.mean(1); d, j = cKDTree(Q).query(m); g = np.nonzero(d < .008)[0]; g = g[np.argsort(m[g, 0])]
    print("=== %s / %s : %d bords, jeu median %.2f mm, 95 %% %.2f, max %.2f" % (a, b, len(g), *np.percentile(d[g] * 1000, (50, 95, 100))))
    for k in g[::max(1, len(g) // 30)]: P = m[k] / .0254; print("  x %7.2f a %8.2f y %6.2f  jeu %.2f mm" % (P[0], -P[1], P[2], d[k] * 1000))
