# positions de repos sur le caisson isole ou contre une piece : le bouchon garde son inclinaison ; chute verticale jusqu'au contact depuis une position libre
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1]); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import articulations as AR
def som(o):
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return np.c_[c[:, 0], c[:, 2], -c[:, 1]] / IN
HORS = ("PORTE_", "VIS_PORTE_", "TIRANT_", "TIGE_", "FERRURE_TIRANT_", "BOUCHON_HUILE")
V, F, N, k = [], [], [], 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or o.name.startswith(HORS): continue
    v = som(o)
    if not len(v) or v[:, 0].max() < 1: continue
    o.data.calc_loop_triangles(); t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t); V.append(v); F.append(t.reshape(-1, 3) + k); N += [o.name] * (len(t) // 3); k += len(v)
V, F = np.vstack(V), np.vstack(F); N = np.array(N); T = BVHTree.FromPolygons(V.tolist(), F.tolist())
b = bpy.data.objects["BOUCHON_HUILE"]; M0 = np.array(AR.pose_bouchon(0)); M1 = np.array(AR.pose_bouchon(AR.IMAGES)); Q0 = som(b); R = M1 @ np.linalg.inv(M0); bl = np.c_[Q0[:, 0], -Q0[:, 2], Q0[:, 1]] * IN; q = bl @ R[:3, :3].T + R[:3, 3]; q = np.c_[q[:, 0], q[:, 2], -q[:, 1]] / IN - np.array([M1[0, 3], M1[2, 3], -M1[1, 3]]) / IN
me = b.data; me.calc_loop_triangles(); tr = [tuple(t.vertices) for t in me.loop_triangles]
u, iv = np.unique(np.round(q / .18).astype(int), axis=0, return_index=True); S = q[iv]; print("points du bouchon", len(S), "/", len(q))
def croise(c): return len(BVHTree.FromPolygons((q + c).tolist(), tr).overlap(T))
def dist(c):
    d = [T.find_nearest(Vector(p), 3.0) for p in (S + c)]; return min((e[3], N[e[2]]) for e in d if e[0] is not None) if any(e[0] is not None for e in d) else (3.0, "")
# normales proches de l'axe du bouchon : plans ou il poserait a plat
tri = V[F]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; n /= np.maximum(2 * ar, 1e-12)[:, None]; c = tri.mean(1); D = AR.D_BOUCHON
k = (n @ D > np.cos(np.radians(12))) & (c[:, 0] > 2) & (c[:, 1] > -5); from collections import Counter
C = Counter()
for i in np.nonzero(k)[0]: C[(N[i], *np.round(c[i] / 3).astype(int) * 3)] += ar[i]
print("surfaces perpendiculaires a l'axe :"); [print("  %.1f po2" % a, g) for g, a in C.most_common(14)]
# repos sur le caisson : chute verticale depuis 3 pouces au-dessus
res = []
for x in np.arange(11, 24, .5):
    for a in np.arange(-76, -58, .5):
        y = 9.0; libre = False
        while y > -1:
            r = croise(np.array([x, y, a]))
            if r == 0: libre = True; y -= .25
            elif libre: break
            else: y -= .5
        if not libre or y <= -1: continue
        lo, hi = y, y + .25
        for _ in range(4):
            m = (lo + hi) / 2
            if croise(np.array([x, m, a])): lo = m
            else: hi = m
        P = S + np.array([x, hi, a]); ct = [(T.find_nearest(Vector(p), .15), p) for p in P]; ct = [(N[e[2]], (p - [x, hi, a]).round(1).tolist()) for e, p in ct if e[0] is not None]
        res.append((x, hi, a, len(ct), sorted({e[0] for e in ct})))
for r in res:
    if len(r[4]) >= 2: print("x %.1f y %.2f a %.1f contacts %d %s" % r)
print("positions seulement sur une piece", Counter(r[4][0] for r in res if len(r[4]) == 1))
