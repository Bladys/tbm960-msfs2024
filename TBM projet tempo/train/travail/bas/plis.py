# -*- coding: utf-8 -*-
"""Plis d'un maillage : aretes dont les deux faces se replient l'une sur l'autre (angle > seuil), avec leur place dans le repere T."""
import sys, math, bpy, bmesh
import numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path[:0] = [W + "/train/src"]
import cotes_train as K
from geo import *
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); opt = dict(x.split("=", 1) for x in a[1:]); seuil = float(opt.get("angle", 115)); noms = opt.get("noms", "").split(",") if "noms" in opt else None
I = np.linalg.inv(np.array(K.T2H, float)); Y2 = np.linalg.inv(np.array(VERS_BLENDER, float)); tot = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith("BAS_") or (noms and o.name not in noms): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); n = 0; L = []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        f, g = e.link_faces
        if min(f.calc_area(), g.calc_area()) < 1e-12: L.append((999, e, 0)); continue
        an = math.degrees(f.normal.angle(g.normal, 0))
        if an > seuil: L.append((an, e, 1))
    for an, e, _ in sorted(L, key=lambda q: -q[0]):
        p = (e.verts[0].co + e.verts[1].co) / 2; q = I @ (Y2 @ np.array([p.x / IN, p.y / IN, p.z / IN, 1.0])); f, g = e.link_faces
        ar = sorted((f.calc_area(), g.calc_area())); l = max(x.calc_length() for x in e.link_faces[0].edges), max(x.calc_length() for x in e.link_faces[1].edges)
        print("PLI %-22s angle %5.1f  long %.4f  T(%.3f %.3f %.3f)  aires %.6f %.6f hauteurs %.4f %.4f" % (o.name, an, e.calc_length() / IN, q[0], q[1], q[2], ar[0] / IN ** 2, ar[1] / IN ** 2, 2 * f.calc_area() / l[0] / IN, 2 * g.calc_area() / l[1] / IN)); n += 1
    print("TOTAL %-22s %d" % (o.name, n)); tot += n; bm.free()
print("FIN", tot)
