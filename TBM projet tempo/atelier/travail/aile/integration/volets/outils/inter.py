# -*- coding: utf-8 -*-
"""lignes d'intersection exactes entre paires de pieces : inter.py -- ens.blend "0,1" "A:B:k;C:D:k" ; k = rail du repere (s,h,t mm) ; rend les amas (boite s,h,t) et la profondeur du croisement (longueur des segments)"""
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K, cotes_aile as G
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(suppress=True, precision=1, linewidth=200)
bpy.ops.wm.open_mainfile(filepath=A[0]); C = {}
def lit(n):
    if n in C: return C[n]
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); C[n] = (c, t.reshape(-1, 3), o["os"]); return C[n]
def coupe(T1, T2):
    """segment d'intersection de deux triangles, ou None"""
    P = []
    for X, Y in ((T1, T2), (T2, T1)):
        n = np.cross(Y[1] - Y[0], Y[2] - Y[0]); l = np.linalg.norm(n)
        if l < 1e-12: return None
        d = (X - Y[0]) @ (n / l)
        for i in range(3):
            j = (i + 1) % 3
            if d[i] * d[j] < 0:
                q = X[i] + (X[j] - X[i]) * d[i] / (d[i] - d[j]); e0, e1, w = Y[1] - Y[0], Y[2] - Y[0], q - Y[0]; a, b, c = e0 @ e0, e0 @ e1, e1 @ e1; D = a * c - b * b
                if D < 1e-18: continue
                u, v = (c * (w @ e0) - b * (w @ e1)) / D, (a * (w @ e1) - b * (w @ e0)) / D
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: P.append(q)
    return P if P else None
for v in [float(x) for x in A[1].split(",")]:
    M = K.etat(volet=v)
    for z in A[2].split(";"):
        a, b, k = z.split(":"); W_ = []
        for n in (a, b): c, t, os_ = lit(n); m = np.asarray(M.get(os_, np.eye(4))); W_.append((c @ m[:3, :3].T + m[:3, 3], t))
        (ca, ta), (cb, tb) = W_; L = BVHTree.FromPolygons(ca.tolist(), ta.tolist()).overlap(BVHTree.FromPolygons(cb.tolist(), tb.tolist())); P = []
        for i, j in L:
            q = coupe(ca[ta[i]], cb[tb[j]])
            if q: P += q
        if not P: print("volet %.3f %s x %s : rien (%d boites)" % (v, a, b, len(L))); continue
        P = np.array(P); Q = G.RAILS[k].sht(P); am = []
        for i in range(len(P)):
            for g in am:
                if (np.abs(Q[i] - np.array(g[0])) < 9).all() or np.min(np.linalg.norm(Q[g[1]] - Q[i], axis=1)) < 9: g[1].append(i); break
            else: am.append([Q[i], [i]])
        print("volet %.3f %s x %s : %d points, %d amas" % (v, a, b, len(P), len(am)))
        for _, g in sorted(am, key=lambda g: -len(g[1]))[:10]: print("     %4d pts  s %s..%s h %s..%s t %s..%s   x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f" % (len(g), *np.stack([Q[g].min(0), Q[g].max(0)], 1).ravel().round(1), *np.stack([P[g].min(0), P[g].max(0)], 1).ravel()))
