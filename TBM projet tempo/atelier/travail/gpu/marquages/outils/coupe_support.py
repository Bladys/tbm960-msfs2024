"""Hauteurs d'une pièce porteuse le long d'une ligne (mm), pour voir où une étiquette reste à plat. blender ... -- fichier piece cote s ymin ymax"""
import sys, os
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"); import chemin, file_attente
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN = .0254
o = bpy.data.objects[a[1]]; c = float(a[2]); me = o.data; V = [o.matrix_world @ v.co for v in me.vertices]; t = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in me.polygons])
for s in [float(v) for v in a[3].split(",")]:
    print("s", s, " ".join("%d:%s" % (y, "--" if (q := t.ray_cast(Vector((c * .5, s / 1000, y / 1000)), Vector((-c, 0, 0)), 1.0))[0] is None else "%.2f" % (abs(q[0].x) * 1000)) for y in range(int(a[4]), int(a[5]) + 1, 3)))
