# chemin du bouchon jusqu'a son lieu de repos sur le caisson : scene finale portes ouvertes, recherche des points de passage
import bpy, sys, os, numpy as np, math
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1]); IN = .0254
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import articulations as AR
NPZ = A[2]
if not os.path.exists(NPZ):
    bpy.ops.wm.open_mainfile(filepath=A[0]); C = bpy.data.objects["COMMANDES"]; C["PORTE_GAUCHE"] = C["PORTE_DROITE"] = 100.0; C.update_tag(); bpy.context.view_layer.update()
    def som(o):
        c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return np.c_[c[:, 0], c[:, 2], -c[:, 1]] / IN
    V, F, N, k = [], [], [], 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name == "BOUCHON_HUILE" or not len(o.data.polygons): continue
        v = som(o); o.data.calc_loop_triangles(); t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); g = v[t]; m = (g[..., 0].max(1) > -2) & (g[..., 2].min(1) < -40) & (g[..., 1].max(1) > -6); V.append(v); F.append(t[m] + k); N += [o.name] * int(m.sum()); k += len(v)
    b = bpy.data.objects["BOUCHON_HUILE"]; b.data.calc_loop_triangles(); np.savez(NPZ, V=np.vstack(V), F=np.vstack(F), N=np.array(N), Q=som(b), T=np.array([t.vertices for t in b.data.loop_triangles]))
d = np.load(NPZ); V, F, N, Q, tr = d["V"], d["F"], d["N"], d["Q"], d["T"]; T = BVHTree.FromPolygons(V.tolist(), F.tolist()); print("scene", len(F), "triangles", flush=True)
def mat(M): M = np.array(M); R = M[:3, :3]; P = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0.)));  return P @ R @ P.T, P @ M[:3, 3] / IN
R0, t0 = mat(AR.pose_bouchon(0)); R1, _ = mat(AR.pose_bouchon(AR.IMAGES)); rel = (Q - t0) @ R0      # points dans le repere propre du bouchon
fin = rel @ R1.T; _, iv = np.unique(np.round(fin / .2).astype(int), axis=0, return_index=True); S = fin[iv]
def libre(c): return not BVHTree.FromPolygons((fin + c).tolist(), [tuple(t) for t in tr]).overlap(T)
def proche(P, mx=3.0):
    m = (mx, "")
    for p in P:
        e = T.find_nearest(Vector(p), m[0])
        if e[0] is not None and e[3] < m[0]: m = (e[3], str(N[e[2]]))
    return m
# lieu de repos : sur le caisson, incline vers les gaines, contre elles
def pose(x, a, y=9.0):
    y = 4.9
    if not libre(np.array([x, y, a])): return None
    while libre(np.array([x, y - .05, a])):
        y -= .05
        if y < 2: return None
    lo, hi = y - .05, y
    for _ in range(4):
        m = (lo + hi) / 2
        if libre(np.array([x, m, a])): hi = m
        else: lo = m
    return hi
best = None
for x0, a0 in ((17.6, -69.2), (18.0, -69.5), (18.4, -69.4), (18.0, -70.0)):
    t = 0.0
    while pose(x0 + .707 * (t + .1), a0 - .707 * (t + .1)) is not None and t < 4: t += .1
    x, a = x0 + .707 * t, a0 - .707 * t; y = pose(x, a)
    if y is None: print("pas libre", x0, a0); continue
    P = fin[::1] + np.array([x, y, a]); ct = {}
    for p in P:
        e = T.find_nearest(Vector(p), .16)
        if e[0] is not None: ct.setdefault(str(N[e[2]]), []).append((round(e[3], 2), *(p - np.array([x, y, a])).round(1)))
    print("depart %.1f %.1f : repos x %.2f y %.2f a %.2f" % (x0, a0, x, y, a), {k: (min(v), len(v)) for k, v in ct.items()}, flush=True)
