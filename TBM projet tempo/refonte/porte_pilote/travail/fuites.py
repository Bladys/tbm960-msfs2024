# d'ou voit-on le dos d'une piece ? directions des rayons qui s'echappent
import sys, os
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; src, noms = A[0], A[1].split(",")
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=src); IN = .0254; N = 160; i = np.arange(N) + .5; z = 1 - i / N; ph = i * 2.399963; r = np.sqrt(1 - z * z); H = np.c_[r * np.cos(ph), r * np.sin(ph), z]
def lit(o):
    me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); n = np.empty(len(me.loop_triangles) * 3, np.float32); me.loop_triangles.foreach_get("normal", n); return V.reshape(-1, 3), T.reshape(-1, 3), n.reshape(-1, 3)
VV, TT, b = [], [], 0
for o in bpy.context.scene.objects:
    if o.type != "MESH" or not o.name.startswith("PP_") or str(o.get("os", "")).startswith("FUSELAGE") or o.name.startswith(("PP_VOYANTS_VERRE", "PP_PHARE_VERRE", "PP_COUTURE", "PP_LISERE", "PP_LEVIER", "PP_BOUTON", "PP_PENE", "PP_CORDON")): continue
    V, T, _ = lit(o); VV.append(V); TT.append(T + b); b += len(V)
t = BVHTree.FromPolygons(np.concatenate(VV).tolist(), np.concatenate(TT).tolist())
for nom in noms:
    o = bpy.data.objects[nom]; V, T, n = lit(o); P = V[T]; a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2 / IN ** 2; L = []
    for f in range(len(T)):
        z_ = -n[f] / np.linalg.norm(n[f]); x = np.cross(z_, [0, 0, 1.0] if abs(z_[2]) < .9 else [1.0, 0, 0]); x /= np.linalg.norm(x); y = np.cross(z_, x); c = P[f].mean(0); D = H @ np.stack([x, y, z_]); e = [d for d in D if t.ray_cast(Vector(c + z_ * 2e-5), Vector(d), 3.0)[0] is None]
        if len(e) > 1: L.append((a[f] * len(e), f, c / IN, np.array(e)))
    for w, f, c, e in sorted(L, key=lambda x: -x[0])[:8]: m = e.mean(0); m /= np.linalg.norm(m); print("%s triangle %d aire %.2f centre H (%.2f %.2f %.2f) : %d rayons libres sur %d, direction moyenne H (%.2f %.2f %.2f), ecart %.2f" % (nom, f, a[f], c[0], c[2], -c[1], len(e), N, m[0], m[2], -m[1], np.linalg.norm(e.mean(0))))
