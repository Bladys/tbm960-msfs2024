# -*- coding: utf-8 -*-
"""Controle exact (triangles) du mouvement de l'issue : blender -b -P exact.py -- <blend> levee | suite <n> | pose s,s,s"""
import sys, time
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src"; sys.path.insert(0, SRC); import file_attente
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import mouv_fus_vitrage as M, cotes_fuselage as F
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; FI, MO = {}, {}
LO, HI = np.array([-29, -17, -245.0]), np.array([26, 38, -150.0])
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE_"): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    if np.any(c.max(0) < LO) or np.any(c.min(0) > HI): continue
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); g = o["os"]
    if g.startswith("ISSUE"): MO[o.name] = (g, c, t)
    else:
        q = c[t]; k = np.all((q.max(1) > LO) & (q.min(1) < HI), 1); FI[o.name] = (c, t[k], BVHTree.FromPolygons(c.tolist(), t[k].tolist()))
tri = lambda c, t: BVHTree.FromPolygons(c.tolist(), t.tolist())


def seme(V, T, pas):
    P = V[T]; R = [V]
    while len(P):
        l = np.max(np.linalg.norm(P - np.roll(P, 1, 1), axis=2), 1); k = l <= pas; R.append(P[k].mean(1)); P = P[~k]
        if len(P): a, b, c = P[:, 0], P[:, 1], P[:, 2]; ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2; P = np.concatenate([np.stack(x, 1) for x in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    return np.concatenate(R)


PT = {}
for n, (g, c, t) in MO.items(): p = seme(c, t, .7); _, i = np.unique(np.round(p / .35), axis=0, return_index=True); PT[n] = p[i]


def controle(R, ignore=(), rayon=1.0):
    """(jeu minimal, piece fixe, point) et couples de pieces dont des triangles se coupent"""
    best = (9.0, "", None); X = []
    for n, (g, c, t) in MO.items():
        T = R[g]; q = c @ T[:3, :3].T + T[:3, 3]; b = tri(q, t); p = PT[n] @ T[:3, :3].T + T[:3, 3]; lo, hi = q.min(0) - 1, q.max(0) + 1
        for m, (cf, tf, bf) in FI.items():
            if (n, m) in ignore or not len(tf): continue
            f = cf[tf]; k = np.all((f.max(1) > lo) & (f.min(1) < hi), 1)
            if not k.any(): continue
            o = b.overlap(bf)
            if o: X.append((n, m, len(o)))
            fl, fh = cf[np.unique(tf[k])].min(0) - 1, cf[np.unique(tf[k])].max(0) + 1; w = p[np.all((p > fl) & (p < fh), 1)]
            for v in w:
                r = bf.find_nearest(Vector(v), min(best[0], rayon))
                if r[0] is not None and r[3] < best[0]: best = (r[3], n + " / " + m, tuple(np.round(v, 1)))
            u = np.unique(tf[k]); v0 = cf[u]; v0 = v0[np.all((v0 > lo) & (v0 < hi), 1)]
            for v in v0:
                r = b.find_nearest(Vector(v), min(best[0], rayon))
                if r[0] is not None and r[3] < best[0]: best = (r[3], n + " / " + m, tuple(np.round(v, 1)))
    return best, X


ferme = {g: np.eye(4) for g in {v[0] for v in MO.values()}}; t0 = time.time(); (d, n, p), X0 = controle(ferme); IG = {(a, b) for a, b, _ in X0}; print("ferme : couples qui se touchent", X0, "%.1f s" % (time.time() - t0), flush=True)
if A[1] == "levee":
    for b in [float(v) for v in A[2].split(",")]:
        L = []
        for x in (0, .05, .1, .15):
            for y in np.arange(0, 1.0, .06) if b > 8 else np.arange(0, .4, .04):
                P = M.glisse(np.array([x, y, 0])) @ F.matrice(M.PIVOT, M.PIVOT + M.AXE, -b); c = ("bascule",); R = {g: P for g in ferme}; (d, n, p), X = controle(R, IG); L.append((-9 if X else 0, d, x, round(float(y), 2), n))
        L.sort(reverse=True); print("%4.1f " % b, ["x %.2f y %.2f jeu %.3f%s" % (l[2], l[3], l[1], "" if l[0] == 0 else " COUPE") for l in L[:7]], L[0][4], flush=True)
else:
    S = np.linspace(0, 1, int(A[2])) if A[1] == "suite" else [float(v) for v in A[2].split(",")]
    for s in S:
        R = M.pose(None, dict(issue=float(s))); (d, n, p), X = controle(R); X = [x for x in X if (x[0], x[1]) not in IG or s > .4]; print("%.3f jeu %.3f %-60s %s %s" % (s, d, n, p, ("COUPE " + str(X)) if X else ""), flush=True)
print("%.0f s" % (time.time() - t0))
