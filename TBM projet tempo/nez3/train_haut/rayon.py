"""rayon.py -- fichier.blend vue u,v u,v ... : objet touche par chaque pixel de la vue (etat de la photo)"""
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut")
from proj import *
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); SC = bpy.context.scene; v = Vue(A[1]); M = K.etat(1.0, v.c.get("compression", 0.), v.c.get("braquage", 0.), 0.); VB = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
for o in SC.objects:
    if o.type == "MESH" and "os" in o: m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * .0254; o.matrix_world = Matrix(B.tolist()) @ o.matrix_world
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for s in A[2:]:
    u, w = (float(x) for x in s.split(",")); d = v.rayon(u, w); d = d / np.linalg.norm(d); p = v.o.copy(); L = []
    for _ in range(4):
        ok, loc, n, i, o, _m = SC.ray_cast(dg, Vector(VB @ p * .0254), Vector(VB @ d))
        if not ok: break
        h = VB.T @ np.array(loc) / .0254; mat = o.data.materials[o.data.polygons[i].material_index].name if o.data.materials else ""; L.append("%s[%s] (%.2f, %.2f, %.2f)" % (o.name, mat, *h)); p = h + d * .03
    print("RAYON", s, " | ".join(L))
