# rayon.py -- <blend> <vue> x,y x,y ... : pieces traversees par la ligne de visee d'un pixel de la vue (1172 x 938), de l'avant vers l'arriere
import sys, math
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_jambe/scripts"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_jambe/src")
import bpy, numpy as np, json
from mathutils import Vector, Matrix
import cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); import cam
V = cam.Vue(A[1]); c = cam.CAM[V.q["photo"]]; M = K.etat(1.0, c.get("compression", 0.), c.get("braquage", 0.), 0.); VB = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
P = [o for o in bpy.data.objects if o.type == "MESH" and "os" in o]
for a in A[2:]:
    u = [float(v) for v in a.split(",")]; o, d = V.rayon(u, "JAMBE"); T = V.E["JAMBE"] @ K.T2H; o = (T @ np.r_[o, 1])[:3]; d = T[:3, :3] @ d; L = []
    for q in P:
        m = M[q["os"]]; I = np.linalg.inv(m); oo = (I @ np.r_[o, 1])[:3]; dd = I[:3, :3] @ d; w = q.matrix_world.inverted(); p = w @ Vector((VB @ oo * .0254).tolist()); e = (w.to_3x3() @ Vector((VB @ dd).tolist())).normalized()
        h = q.ray_cast(p, e)
        if h[0]: L.append((((q.matrix_world @ h[1]) - Vector((VB @ oo * .0254).tolist())).length / .0254, q.name, q.data.materials[q.data.polygons[h[3]].material_index].name))
    print("PIXEL", a, "->", ["%.1f %s [%s]" % x for x in sorted(L)[:7]])
