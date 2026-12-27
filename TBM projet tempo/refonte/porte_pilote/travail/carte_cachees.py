# ou sont les triangles jamais vus des garnitures, et lesquels le module compte deja comme caches ? (reprend jamais_vues.py ; classe par fonctions cache_* du module)
import sys, os
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; src, SF = A[0], A[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import pieces_fus_porte_pilote as M
M.trous_()
bpy.ops.wm.open_mainfile(filepath=src); IN = .0254; N = 40; i = np.arange(N) + .5; z = 1 - i / N; ph = i * 2.399963; r = np.sqrt(1 - z * z); H = np.c_[r * np.cos(ph), r * np.sin(ph), z]
def lit(o):
    me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); n = np.empty(len(me.loop_triangles) * 3, np.float32); me.loop_triangles.foreach_get("normal", n); return V.reshape(-1, 3), T.reshape(-1, 3), n.reshape(-1, 3)
VV, TT, b = [], [], 0
for o in bpy.context.scene.objects:
    if o.type != "MESH" or not o.name.startswith("PP_") or str(o.get("os", "")).startswith("FUSELAGE") or o.name.startswith(("PP_VOYANTS_VERRE", "PP_PHARE_VERRE", "PP_COUTURE", "PP_LISERE", "PP_LEVIER", "PP_BOUTON", "PP_PENE", "PP_CORDON")): continue
    V, T, _ = lit(o); VV.append(V); TT.append(T + b); b += len(V)
t = BVHTree.FromPolygons(np.concatenate(VV).tolist(), np.concatenate(TT).tolist())
for nom, ca in (("PP_GARNITURE_BAS", M.cache_bas), ("PP_GARNITURE_HAUT", M.cache_haut), ("PP_ACCOUDOIR", M.cache_acc)):
    V, T, n = lit(bpy.data.objects[nom]); P = V[T]; C = P.mean(1); vu = np.zeros(len(T), bool)
    for f in range(len(T)):
        z_ = n[f] / max(np.linalg.norm(n[f]), 1e-9); x = np.cross(z_, [0, 0, 1.0] if abs(z_[2]) < .9 else [1.0, 0, 0]); x /= np.linalg.norm(x); y = np.cross(z_, x); D = H @ np.stack([x, y, z_])
        vu[f] = any(t.ray_cast(Vector(p + z_ * 2e-5), Vector(d), 3.0)[0] is None for p in (C[f], C[f] + .8 * (P[f][0] - C[f]), C[f] + .8 * (P[f][1] - C[f]), C[f] + .8 * (P[f][2] - C[f])) for d in D)
    h = lambda p: np.c_[p[:, 0], p[:, 2], -p[:, 1]]; Q, nh, a = h(C / IN), h(n), np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2 / IN ** 2; cv = ca(h(V / IN)); k = cv[T].all(1)
    print("== %s : %d tri, %d jamais vus (%.0f in2) ; %d comptes caches par le module, dont %d vus ; %d jamais vus que le module ignore (%.0f in2)" % (nom, len(T), (~vu).sum(), a[~vu].sum(), k.sum(), (k & vu).sum(), (~vu & ~k).sum(), a[~vu & ~k].sum()))
    q = ~vu & ~k; ax = np.abs(nh).argmax(1) * 2 + (nh[np.arange(len(nh)), np.abs(nh).argmax(1)] > 0); L = {}
    for f in np.nonzero(q)[0]: L.setdefault((("-x", "+x", "-y", "+y", "-a", "+a")[ax[f]], int(Q[f][1] // 5) * 5, int(Q[f][2] // 8) * 8), []).append(f)
    for c, v in sorted(L.items(), key=lambda x: -len(x[1]))[:16]: m = Q[v].mean(0); print("   normale %s, y %d.., a %d.. : %4d tri %6.1f in2, centre moyen (%.2f %.2f %.2f), normale moyenne (%.2f %.2f %.2f)" % (*c, len(v), a[v].sum(), *m, *nh[v].mean(0)))
