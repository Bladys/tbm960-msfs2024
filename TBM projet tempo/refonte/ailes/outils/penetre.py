# -*- coding: utf-8 -*-
"""bl penetre.py -- <ensemble.blend> <piece> <piece> … : profondeur (mm) dont les sommets de l'une entrent dans la matiere de l'autre, au repos (rayons dans trois directions, nombre impair de faces traversees dans les trois)."""
import sys, numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def pose(n):
    o = bpy.data.objects[n]; V = [o.matrix_world @ v.co for v in o.data.vertices]; return V, BVHTree.FromPolygons(V, [tuple(p.vertices) for p in o.data.polygons])
def dedans(t, p):
    for d in (Vector((.31, .17, .93)), Vector((-.71, .52, .48)), Vector((.12, -.97, .2))):
        d = d.normalized(); q = p.copy(); k = 0
        while k < 99:
            h = t.ray_cast(q, d)
            if h[0] is None: break
            k += 1; q = h[0] + d * 1e-6
        if k % 2 == 0: return False
    return True
for a, b in zip(A[1::2], A[2::2]):
    (Va, Ta), (Vb, Tb) = pose(a), pose(b)
    for n, V, m, T in ((a, Va, b, Tb), (b, Vb, a, Ta)):
        D = [(T.find_nearest(p)[3] * 1000, p) for p in V if dedans(T, p)]; D.sort(key=lambda x: -x[0]); print("=== %s dans %s : %d sommets sur %d, au plus %.2f mm" % (n, m, len(D), len(V), D[0][0] if D else 0), [tuple(round(c / .0254, 2) for c in (p.x, p.z, -p.y)) + (round(d, 2),) for d, p in D[:4]])
