# -*- coding: utf-8 -*-
"""bornes (x, y, a) en pouces des pieces dont le nom commence par ... : bl bornes.py <fichier> NOM,NOM [coupe=a]"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; N = tuple(A[1].split(","))
with bpy.data.libraries.load(A[0], link=False) as (a, b): b.objects = [n for n in a.objects if n.startswith(N)]
for o in b.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in b.objects:
    if o.type != "MESH" or not len(o.data.vertices): continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]) / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; print("%-40s x %7.2f %7.2f   y %7.2f %7.2f   a %8.2f %8.2f  %5d tri  %s" % (o.name, *np.stack([H.min(0), H.max(0)], 1).ravel(), sum(len(p.vertices) - 2 for p in o.data.polygons), [m.name for m in o.data.materials if m][:3]))
    if len(A) > 2 and A[2].startswith("coupe="):
        z = float(A[2][6:]); k = np.abs(H[:, 2] - z) < .6; print("   pres de", z, np.round(H[k][np.argsort(H[k][:, 1])][:: max(1, k.sum() // 14)], 2).tolist())
