# -*- coding: utf-8 -*-
"""Compare les trappes d'un essai (train1.blend, fermees par la cinematique) a celles du modele installe dans le jeu (jeu_TRAIN_PORTE_*.npy, fermees) et a la peau du ventre.
bl mesure_porte.py <train1.blend>"""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "..", "avion", "src"))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import cotes_train as K
from peau_ventre import y_peau
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; E = K.etat(0.0, None, 0, 0); D = os.path.join(ICI, "..")


def pieces(g):
    V, T, M = [], [], []; n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.get("os") != g: continue
        me = o.data; me.calc_loop_triangles(); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); h = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; h = h @ E[g][:3, :3].T + E[g][:3, 3]
        t = np.zeros(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", t); mi = np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("material_index", mi)
        V.append(h); T.append(t.reshape(-1, 3) + n); M += [(o.name, me.materials[i].name if len(me.materials) else "") for i in mi]; n += len(h)
    return np.concatenate(V), np.concatenate(T), M


def points(V, T, k=6000, g=0):
    P = V[T]; a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); r = np.random.default_rng(g); i = r.choice(len(T), k, p=a / a.sum()); u, v = r.random(k), r.random(k); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]
    return P[i, 0] + (P[i, 1] - P[i, 0]) * u[:, None] + (P[i, 2] - P[i, 0]) * v[:, None], i


def bvh(V, T): return BVHTree.FromPolygons([Vector(p) for p in V], [tuple(int(i) for i in t) for t in T])


def stat(n, d): d = np.abs(d) * 25.4; print("   %-46s mediane %.2f  95 %% %.2f  maxi %.2f mm" % (n, np.median(d), np.percentile(d, 95), d.max()))


for c in "GD":
    V, T, M = pieces("PORTE_" + c); W, U = np.load(os.path.join(D, "jeu_TRAIN_PORTE_%s_MESH.npy" % c)).astype(float), np.load(os.path.join(D, "jeu_TRAIN_PORTE_%s_MESH_tri.npy" % c)).reshape(-1, 3).astype(int)
    print("PORTE_" + c, "source min", V.min(0).round(3), "max", V.max(0).round(3), len(T), "triangles"); print("         jeu    min", W.min(0).round(3), "max", W.max(0).round(3), len(U), "triangles")
    k = np.array([m[0].startswith("TRAPPE_PORTE") for m in M]); Pp = V[T[k]]; print("   panneau seul  min", Pp.reshape(-1, 3).min(0).round(3), "max", Pp.reshape(-1, 3).max(0).round(3), "matieres", sorted({m[1] for m, q in zip(M, k) if q}))
    # peau exterieure : points dont la normale regarde vers le bas et qui sont a moins de .05 in de la peau
    q, i = points(V, T[k], 20000); N = np.cross(Pp[:, 1] - Pp[:, 0], Pp[:, 2] - Pp[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; e = np.array([y_peau(x, a) for x, _, a in q]); ext = (N[i][:, 1] < -.5) & (np.abs(q[:, 1] - e) < .06); stat("dehors / peau du ventre (n = %d)" % ext.sum(), (q[:, 1] - e)[ext])
    B = bvh(W, U); stat("dehors / trappe du jeu", np.array([B.find_nearest(Vector(p))[3] for p in q[ext]])); r, j = points(W, U, 20000, 1); NJ = W[U]; NJ = np.cross(NJ[:, 1] - NJ[:, 0], NJ[:, 2] - NJ[:, 0]); NJ /= np.maximum(np.linalg.norm(NJ, axis=1), 1e-12)[:, None]; e = np.array([y_peau(x, a) for x, _, a in r]); exj = (NJ[j][:, 1] < -.5) & (np.abs(r[:, 1] - e) < .06)
    C = bvh(V, T); d = np.array([C.find_nearest(Vector(p))[3] for p in r]); stat("trappe du jeu, dehors / la notre", d[exj]); stat("trappe du jeu, tout / la notre", d); loin = np.argsort(-d)[:400]; print("   points du jeu les plus loin de la notre (x, y, a, mm) :", [tuple(np.r_[r[l], d[l] * 25.4].round(1)) for l in loin[::40]])
    for a in (-46, -50, -60, -70, -80, -85, -90, -92, -92.8):
        s = lambda Q: (lambda R: (R[:, 0].min(), R[:, 0].max()) if len(R) else (0, 0))(Q[np.abs(Q[:, 2] - a) < .25]); z, y = points(V, T[k], 60000, 2)[0], points(W, U, 60000, 3)[0]; y = y[np.abs(y[:, 1] - np.array([y_peau(x, b) for x, _, b in y])) < .3]; print("   a %6.1f  x source %.3f %.3f   jeu (pres de la peau) %.3f %.3f" % (a, *s(z), *s(y)))
