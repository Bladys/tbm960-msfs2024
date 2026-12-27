# coupe_nervure.py <blend> OBJET COMPAS s x0,x1 [sens] : profil du maillage et normales interpolees le long d'une coupe s = constante
import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import bpy, cotes_train as K
from mathutils import Vector; from mathutils.bvhtree import BVHTree; from mathutils.geometry import barycentric_transform
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; IN = .0254; T2H = np.array(K.T2H); H2T = np.linalg.inv(T2H); me = o.data
def dirs(v): v = v @ np.array(o.matrix_world)[:3, :3].T; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); return v @ H2T[:3, :3].T
c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; c = c @ H2T[:3, :3].T + H2T[:3, 3]
n = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", n); n = dirs(n.reshape(-1, 3)); P, G = np.array(K.COMPAS_BAS_T if A[2] == "COMPAS_BAS" else K.COMPAS_HAUT_T), np.array(K.COMPAS_GENOU_T); s = (G - P) / np.linalg.norm(G - P); w = np.array([0, -s[2], s[1]]); d = c - P * [0, 1, 1]
c = np.stack([c[:, 0], d @ s, d @ w], 1); n = np.stack([n[:, 0], n @ s, n @ w], 1); me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); l = np.zeros(len(t) * 3, int); me.loop_triangles.foreach_get("loops", l); l = l.reshape(-1, 3)
T = BVHTree.FromPolygons(c.tolist(), t.tolist()); S = float(A[3]); x0, x1 = [float(q) for q in A[4].split(",")]; e = float(A[5]) if len(A) > 5 else 1
for x in np.arange(x0, x1 + 1e-6, .02):
    h = T.ray_cast(Vector((x, S, 2 * e)), Vector((0, 0, -e)))
    if h[0] is None: print("COUPE %.3f vide" % x); continue
    i = h[2]; q = [Vector(c[k]) for k in t[i]]; b = np.linalg.lstsq(np.vstack([c[t[i]].T, np.ones(3)]), np.r_[np.array(h[0]), 1], rcond=None)[0]; m = b @ n[l[i]]; m /= np.linalg.norm(m); print("COUPE x %.3f w %.4f  normale (%.3f %.3f %.3f) face (%.3f %.3f %.3f) tri %d" % (x, h[0][2], *m, *h[1], i))
