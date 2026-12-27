"""Contrôle de pose des étiquettes : blender ... -- fichier.blend [porte]. Pour chaque ETIQUETTE_*, points pris là où l'image est visible (alpha > 0,5) :
enfoui (sous une surface), flotte (plus de 1,2 mm au-dessus), masqué (une autre pièce à moins de 80 mm devant, dans l'axe), sens (haut vers le haut, pas de miroir)."""
import sys, os, json
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import chemin, file_attente
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pieces_gpu_marquages as PM
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IMG = {d["nom"]: d.get("image", d["nom"]) for d in PM.DECORS}; SUR = {d["nom"]: d["sur"] for d in PM.DECORS}
O = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("ETIQUETTE_") and not o.name.startswith("decor")]; V, F, Q = [], [], []
for o in O:
    me = o.data; n0 = len(V); V += [tuple(o.matrix_world @ v.co) for v in me.vertices]
    for p in me.polygons: F.append(tuple(i + n0 for i in p.vertices)); Q.append(o.name)
T = BVHTree.FromPolygons(V, F); print("%d pieces, %d faces" % (len(O), len(F))); A = {}; mauvais = 0


def alpha(n):
    if n not in A:
        i = bpy.data.images.load(W + "gpu/decors/%s.png" % n); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); A[n] = p.reshape(h, w, 4)[..., 3]
    return A[n]


for d in PM.DECORS:
    o = bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())
    if o is None: print("ABSENTE", d["nom"], "sur", d["sur"]); mauvais += 1; continue
    al = alpha(IMG[d["nom"]]); me = o.data; me.calc_loop_triangles(); uv = me.uv_layers["DECOR"].data if "DECOR" in me.uv_layers else me.uv_layers[-1].data; pts = []; rng = np.random.default_rng(3); aire = [t.area for t in me.loop_triangles]; tot = sum(aire); sens = []
    for t, ar in zip(me.loop_triangles, aire):
        P = np.array([tuple(o.matrix_world @ me.vertices[i].co) for i in t.vertices]); U = np.array([uv[i].uv[:] for i in t.loops]); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); J = np.linalg.solve(np.c_[U[1] - U[0], U[2] - U[0]].T, np.array([P[1] - P[0], P[2] - P[0]])); sens.append((J[0], J[1], n, ar))
        for r1, r2 in rng.random((max(6, int(1500 * ar / tot)), 2)):
            if r1 + r2 > 1: r1, r2 = 1 - r1, 1 - r2
            u = U[0] + r1 * (U[1] - U[0]) + r2 * (U[2] - U[0]); x, y = min(al.shape[1] - 1, int(u[0] * al.shape[1])), min(al.shape[0] - 1, int(u[1] * al.shape[0]))
            if al[y, x] > .5: pts.append((P[0] + r1 * (P[1] - P[0]) + r2 * (P[2] - P[0]), n))
    eu, ev, n0 = (sum(np.array(s[k]) * s[3] for s in sens) for k in (0, 1, 2)); n0 /= np.linalg.norm(n0); miroir = np.cross(eu, ev) @ n0 < 0; haut = ev[2] / np.linalg.norm(ev); enf = flo = mas = 0; hmax = 0; qui = {}
    for p, n in pts:
        q = T.ray_cast(Vector(p + n * .004), Vector(-n), .02); h = 9 if q[0] is None else q[3] - .004; enf += h < -2e-5 + 0; flo += h > .0012; hmax = max(hmax, h if h < 9 else 0)
        c = T.ray_cast(Vector(p + n * .0042), Vector(n), .080)
        if c[0] is not None: mas += 1; qui[Q[c[2]]] = qui.get(Q[c[2]], 0) + 1
    k = len(pts) or 1; mot = []
    if enf: mot.append("ENFOUI %.0f %%" % (100 * enf / k))
    if flo: mot.append("FLOTTE %.0f %%" % (100 * flo / k))
    if mas: mot.append("masque %.0f %% %s" % (100 * mas / k, qui))
    if miroir: mot.append("MIROIR")
    if haut < .2: mot.append("haut %.2f" % haut)
    mauvais += bool(mot); print("%-20s sur %-28s %4d points  hauteur max %.2f mm  haut %.2f  %s" % (d["nom"], d["sur"], len(pts), hmax * 1000, haut, " ; ".join(mot) or "bon"))
print("BILAN : %d étiquettes, %d à revoir" % (len(PM.DECORS), mauvais))
