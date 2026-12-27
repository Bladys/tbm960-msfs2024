# quelle piece se voit au joint capot / fuselage : rayons vers le capot, premier objet touche
import bpy, sys, os
from mathutils import Vector, Matrix
from collections import Counter
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); SC = bpy.context.scene
CMD = bpy.data.objects["COMMANDES"]; CMD["TRAIN"] = 100.0; CMD["AMORTISSEUR"] = 68.0; CMD.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
import math
for th in range(-90, 271, 15):
    L = []
    for k in range(0, 61):
        a = -70.0 - k * .1; t = math.radians(th); d = VB @ Vector((math.cos(t), math.sin(t), 0)); c = VB @ Vector((0, 3 if abs(th - 90) < 91 else 0, a)) * IN
        ok, p, n, i, o, m = SC.ray_cast(dg, c + d * 2.0, -d); 
        L.append((round(a, 1), o.name if ok else None, (p - c).length / IN if ok else 0))
    S = []; 
    for a, o, r in L:
        if S and S[-1][1] == o: S[-1][2] = a
        else: S.append([a, o, a, r])
    print("TH %4d " % th, " | ".join("%s %.1f..%.1f r%.2f" % (o, a, b, r) for a, o, b, r in S))
