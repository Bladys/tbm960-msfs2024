# ou poser le bouchon d'huile : carte des hauteurs vue de dessus, chute du bouchon garde a son inclinaison, creux stables
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1]); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import articulations as AR
def som(o):
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return np.c_[c[:, 0], c[:, 2], -c[:, 1]] / IN
HORS = ("PORTE_", "VIS_PORTE_", "TIRANT_", "TIGE_", "FERRURE_TIRANT_", "BOUCHON_HUILE", "BANDE_CENTRALE", "CAPOT_", "VIS_", "VIROLE_AR", "HELICE", "CONE", "PALE")
V, F, N, k = [], [], [], 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or o.name.startswith(HORS): continue
    v = som(o)
    if not len(v) or v[:, 0].max() < 1: continue
    o.data.calc_loop_triangles(); t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t); V.append(v); F.append(t.reshape(-1, 3) + k); N += [o.name] * (len(t) // 3); k += len(v)
V, F = np.vstack(V), np.vstack(F); T = BVHTree.FromPolygons(V.tolist(), F.tolist()); print("scene", len(F), "triangles")
b = bpy.data.objects["BOUCHON_HUILE"]; M0 = np.array(AR.pose_bouchon(0)); M1 = np.array(AR.pose_bouchon(AR.IMAGES)); Q0 = som(b)
def bl(P): return np.c_[P[:, 0], -P[:, 2], P[:, 1]] * IN
def hh(P): return np.c_[P[:, 0], P[:, 2], -P[:, 1]] / IN
R = M1 @ np.linalg.inv(M0); q = bl(Q0) @ R[:3, :3].T + R[:3, 3]; fin = hh(q); c0 = np.array([M1[0, 3], M1[2, 3], -M1[1, 3]]) / IN; q = fin - c0; print("centre final actuel", c0.round(2), "bouchon relatif", q.min(0).round(2), q.max(0).round(2), "axe", AR.D_BOUCHON)
# carte des hauteurs
p = .1; X = np.arange(0, 25, p); Z = np.arange(-76, -40, p); H = np.full((len(X), len(Z)), -30.0); O = np.full(H.shape, -1)
for i, x in enumerate(X):
    for j, z in enumerate(Z):
        r = T.ray_cast(Vector((x, 30, z)), Vector((0, -1, 0)), 60)
        if r[0] is not None: H[i, j] = r[0][1]; O[i, j] = r[2]
np.savez(A[2], H=H, X=X, Z=Z)
# dessous du bouchon par cellule
me = b.data; me.calc_loop_triangles(); tr = np.array([t.vertices for t in me.loop_triangles]); B = BVHTree.FromPolygons(q.tolist(), tr.tolist()); D = []
g = np.arange(-1.6, 1.61, p)
for dx in g:
    for dz in g:
        r = B.ray_cast(Vector((dx, -6, dz)), Vector((0, 1, 0)), 12)
        if r[0] is not None: D.append((int(round(dx / p)), int(round(dz / p)), r[0][1]))
D = np.array(D); print("cellules du dessous", len(D))
G = np.full(H.shape, -99.0); m = 17
for dx, dz, dy in D:
    dx, dz = int(dx), int(dz); G[m:-m, m:-m] = np.maximum(G[m:-m, m:-m], H[m + dx:H.shape[0] - m + dx, m + dz:H.shape[1] - m + dz] - dy)
# creux : minimum local sur +-.6 pouce, et bassin
from itertools import product
C = []
w = 6
for i in range(m + w, H.shape[0] - m - w):
    for j in range(m + w, H.shape[1] - m - w):
        z = G[i - w:i + w + 1, j - w:j + w + 1]
        if G[i, j] <= z.min() + 1e-9 and G[i, j] > -12:
            bord = np.r_[z[0], z[-1], z[:, 0], z[:, -1]].min() - G[i, j]; P = [(H[i + int(dx), j + int(dz)] - dy - G[i, j], int(dx), int(dz), O[i + int(dx), j + int(dz)]) for dx, dz, dy in D]; ct = [(e, dx, dz, N[o]) for e, dx, dz, o in P if e > -.06]
            C.append((bord, X[i], G[i, j], Z[j], ct))
C.sort(key=lambda e: -e[0])
for bord, x, y, z, ct in C[:60]:
    a = np.array([(e[1], e[2]) for e in ct]) * p; th = np.sort(np.degrees(np.arctan2(a[:, 1], a[:, 0]))) if len(a) else np.array([0]); trou = np.max(np.diff(np.r_[th, th[0] + 360])) if len(th) > 1 else 360
    print("centre x %.1f y %.2f a %.1f : rebord %.2f in, contacts %d, plus grand vide entre contacts %.0f deg, %s" % (x, y, z, bord, len(ct), trou, sorted({e[3] for e in ct})))
