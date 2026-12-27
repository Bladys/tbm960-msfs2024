# -*- coding: utf-8 -*-
"""tir.py ens.blend etat=aileron:15 cote=g dir=dx,dy,da pts=x:y:a;... : premiers objets touches par un tir venant de la direction dir vers chaque point (y absent : hauteur de la peau)"""
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
import famille as FA, mouvement as K
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
VB = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); e = K.lit(Q.get("etat", "")); M = K.etat(**e); C = Q.get("cote", "g"); T = []
for o in bpy.context.scene.objects:
    if o.type != "MESH" or "os" not in o or o.get("cote", "") not in ("", C): continue
    c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = np.c_[c.reshape(-1, 3), np.ones(len(o.data.vertices))] @ np.array(o.matrix_world).T; H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    if o["os"] not in K.CHAINES: m = M[o["os"]]; H = H @ m[:3, :3].T + m[:3, 3]
    T.append((o.name, BVHTree.FromPolygons([Vector(v) for v in H], [tuple(p.vertices) for p in o.data.polygons]), [(o.material_slots[p.material_index].name if o.material_slots else "-") for p in o.data.polygons]))
d = np.array([float(v) for v in Q["dir"].split(",")]); d /= np.linalg.norm(d)
for s in Q["pts"].split(";"):
    p = np.array([float(v) for v in s.split(":")]); O = p + 60 * d; L = []
    for n, b, m in T:
        h = b.ray_cast(Vector(O), Vector(-d), 200)
        if h[0] is not None: L.append((h[3], n, m[h[2]], tuple(np.round(h[0], 2))))
    L.sort(); print(s, [(round(a - 60, 2), n, m.split(".")[-1], q) for a, n, m, q in L[:4]])
