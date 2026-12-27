# -*- coding: utf-8 -*-
"""jeu entre chaque etiquette et la piece qui la porte, puis recherche d'une pose sans face mangee : bl decor_jeu.py jambe.blend [nom=placard_pression]"""
import bpy, sys, os, math, numpy as np
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
sys.path.insert(0, os.environ.get("FD", "")); sys.path.insert(0, os.environ.get("CO", ""))
import importlib; FA = importlib.import_module("pieces_aile_jambe"); repere = FA.repere
def arbre(o):
    me = o.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN; return BVHTree.FromPolygons(co.tolist(), [tuple(p.vertices) for p in me.polygons])
def pose(t, d, M):
    l, h, z = d["l"], d["h"], M[:3, 2]; e = .006; pas = max(.28, max(l, h) / 60); nx, ny = max(2, round(l / pas)), max(2, round(h / pas)); X, Y = (np.arange(nx + 1) / nx - .5) * (l - e), (np.arange(ny + 1) / ny - .5) * (h - e)
    def haut(x, y):
        p = M @ np.array([x, y, 2.5, 1]); q = t.ray_cast(Vector(p[:3]), Vector(-z), 6.0); return np.nan if q[0] is None else 2.5 - q[3]
    H = np.array([[haut(x, y) for x in X] for y in Y])
    if d.get("plat"): H[:] = H.max() if d["plat"] == "haut" else np.median(H)
    H = H + .010; pire, ou, n = 9, None, 0; bas = 0
    for x in np.linspace(X[0] + .01, X[-1] - .01, 141):
        for y in np.linspace(Y[0] + .01, Y[-1] - .01, 29):
            i = min(int((x - X[0]) / (X[1] - X[0])), nx - 1); j = min(int((y - Y[0]) / (Y[1] - Y[0])), ny - 1); a, b = (x - X[i]) / (X[1] - X[0]), (y - Y[j]) / (Y[1] - Y[0])
            q = [H[j, i], H[j, i + 1], H[j + 1, i + 1], H[j + 1, i]]
            k1 = q[0] + a * (q[1] - q[0]) + b * (q[2] - q[1]) if a >= b else q[0] + b * (q[3] - q[0]) + a * (q[2] - q[3])
            k2 = q[0] + a * (q[1] - q[0]) + b * (q[3] - q[0]) if a + b <= 1 else q[2] + (1 - a) * (q[3] - q[2]) + (1 - b) * (q[1] - q[2])
            g = min(k1, k2) - haut(x, y); n += 1; bas += g < 0
            if g < pire: pire, ou = g, (round(float(x), 2), round(float(y), 2))
    return pire, ou, bas / n, (nx, ny)
T = {}
for d in FA.DECORS:
    o = bpy.data.objects[d["sur"]]; t = T.setdefault(d["sur"], arbre(o)); print("%-18s jeu mini %+.4f in en %s, part mangee %.1f %%, grille %s" % (d["nom"], *(lambda r: (r[0], r[1], 100 * r[2], r[3]))(pose(t, d, repere(d["o"], d["n"], d["x"])))))
K = dict(a.split("=", 1) for a in A[1:] if "=" in a)
if "nom" in K:
    d0 = next(d for d in FA.DECORS if d["nom"] == K["nom"]); t = T[d0["sur"]]; R = []
    M0 = repere(d0["o"], d0["n"], d0["x"]); ax = M0[:3, 1]
    for l in np.arange(d0["l"], d0["l"] + .75, .07):
        for dx in np.arange(-.14, .15, .04):
            for rot in (-6, -3, 0, 3, 6):
                c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); n = c * M0[:3, 2] + s * M0[:3, 0]; x = c * M0[:3, 0] - s * M0[:3, 2]; o = np.array(d0["o"]) + dx * M0[:3, 0]
                try: g = pose(t, dict(d0, l=l), repere(o, n, x))
                except Exception as e: continue
                R.append((g[0], g[2], round(float(l), 2), round(float(dx), 2), rot, g[3], g[1]))
    R.sort(key=lambda r: -r[0] if r[0] == r[0] else 9)
    for r in R[:14]: print("jeu %+.4f mange %.3f l %.2f dx %+.2f rot %+d grille %s pire en %s" % r)
