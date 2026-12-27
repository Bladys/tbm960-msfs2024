import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for s in ("CABLE_DEROULE", "CABLE_ENROULE", "CABLE_SOUPLE"):
    o, q = bpy.data.objects[s], bpy.data.objects[s + "_TIRETS"]; P = [p.vertices[:] for p in o.data.polygons]; b = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], P); M = q.matrix_world.to_3x3(); Mo = o.matrix_world.to_3x3(); d, e = [], []
    for p in q.data.polygons:
        z = b.find_nearest(q.matrix_world @ p.center); n = (M @ p.normal).normalized(); d.append(n.dot(z[1])); e.append(n.dot((Mo @ o.data.polygons[z[2]].normal).normalized()))
    d, e = np.array(d), np.array(e); print("NORMALES", s, len(d), "faces ; BVH : %d < 0 ; polygones : %d < 0, min %.3f" % ((d < 0).sum(), (e < 0).sum(), e.min()), "sommets par face", sorted({len(p.vertices) for p in q.data.polygons}), sorted({len(p) for p in P}), "det", round(q.matrix_world.determinant(), 3), round(o.matrix_world.determinant(), 3))
