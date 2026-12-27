# ecart entre la surface exacte (champ) et le maillage reduit : ou la reduction a-t-elle abime la forme ?
import sys, os
sys.dont_write_bytecode = True
SF, src = sys.argv[sys.argv.index("--") + 1:][:2]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import fonte as C, pieces_fus_porte_pilote as M
from geo import VERS_BLENDER, IN
bpy.ops.wm.open_mainfile(filepath=src); M.trous_()
for nom, f, lo, hi, pas, ca in (("PP_GARNITURE_HAUT", M.f_haut, (15.2, 3.9, -146.6), (25.9, 28.8, -113.4), .075, M.cache_haut), ("PP_GARNITURE_BAS", M.f_bas, (19.6, -11.4, -145.6), (25.9, 11.2, -113.0), .075, M.cache_bas), ("PP_ACCOUDOIR", M.f_acc, (19.4, .4, -142.2), (24.9, 7.8, -115.8), .07, M.cache_acc)):
    o = bpy.data.objects.get(nom)
    if o is None: continue
    me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / IN @ VERS_BLENDER[:3, :3]; t = BVHTree.FromPolygons(V.tolist(), [tuple(p.vertices) for p in me.polygons])
    P, F_ = C.maille(f, lo, hi, pas * 2); P = P[~ca(P)]; d = np.array([t.find_nearest(Vector(p))[3] for p in P]); print("%s : %d points vus ; ecart moyen %.4f, 99 %% %.3f, max %.3f in" % (nom, len(P), d.mean(), np.percentile(d, 99), d.max()), flush=True); k = np.argsort(-d); pris = []
    for i in k[:4000]:
        if d[i] < .045 or len(pris) >= 14: break
        if all(np.linalg.norm(P[i] - q) > .8 for q in pris): pris.append(P[i]); print("      ecart %.3f en %s ; %d points a plus de .04 a moins de .8 in" % (d[i], np.round(P[i], 2), ((np.linalg.norm(P - P[i], axis=1) < .8) & (d > .04)).sum()))
