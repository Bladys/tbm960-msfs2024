# -*- coding: utf-8 -*-
"""dosvue.py ens.blend vue=NOM etat=.. cote=g avec=.. : pour chaque pixel ou perce.py voit un dos, la suite des pieces traversees par le rayon"""
import sys, os; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); C_ = Q.get("cote", "g"); IN = .0254; et = {**FA.CLES, **dict((k, float(v)) for k, v in (z.split(":") for z in Q.get("etat", "").split(",") if z))}; M = K.etat(**et); T = []
def prend(o, b):
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    if b:
        s = o["os"]
        if s in K.CHAINES: c = K.deforme(s, et[K.CHAINES[s]["cle"]], c, M)
        elif s in M: m = np.asarray(M[s]); c = c @ m[:3, :3].T + m[:3, 3]
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if np.linalg.det(B[:3, :3]) < 0: t = t[:, ::-1]
    T.append((o.name, BVHTree.FromPolygons(c.tolist(), t.tolist())))
bpy.ops.wm.open_mainfile(filepath=Q["avec"])
for o in bpy.data.objects:
    if o.type == "MESH" and len(o.data.polygons): prend(o, False)
nav = len(T); bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type == "MESH" and "os" in o and not o.name.startswith("ETIQUETTE_") and o.get("cote", "") in ("", C_): prend(o, True)
w = FA.VUES[Q["vue"]]; c0, d0, large = w[:3]; foc = w[3] if len(w) > 3 and isinstance(w[3], (int, float)) else 85; W = 320; z = Vector(d0).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); C = Vector(c0) + z * large * foc / 36; n = 0
u0, u1, v0, v1 = [float(q) for q in Q.get("boite", "0,320,0,240").split(",")]
for py in range(int(v0), int(v1)):
    for px in range(int(u0), int(u1)):
        u, v = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * v * 36 / foc - z).normalized(); L = []
        for nom, b in T:
            h = b.ray_cast(C, d)
            if h[0] is not None: L.append((h[3], nom, tuple(round(q, 2) for q in h[0]), "DOS" if h[1].dot(d) > 0 else "face"))
        L.sort()
        if L and L[0][3] == "DOS" and not any(L[0][1] == T[i][0] for i in range(nav)):
            n += 1
            if n <= 6: print(px, py, L[:4])
print("total", n)
