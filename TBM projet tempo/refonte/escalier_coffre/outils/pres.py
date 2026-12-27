# Toutes les faces d'un objet a moins de r pouces d'un point : pres.py <blend> <objet> x,y,a r
import sys; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]
import bpy, numpy as np, mathutils
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; m = o.data; x, y, a = map(float, A[2].split(",")); M = o.matrix_world; P = [M @ v.co / .0254 for v in m.vertices]; F = [tuple(f.vertices) for f in m.polygons]; T = BVHTree.FromPolygons(P, F); p = mathutils.Vector((x, -a, y))
for c, n, i, d in sorted(T.find_nearest_range(p, float(A[3])), key=lambda t: t[3]):
    f = m.polygons[i]; q = np.array([P[k] for k in f.vertices]); print("face %4d %-14s d %.3f n (%.2f %.2f %.2f) cotes %d aire %.4f centre (%.2f %.2f %.2f) v %s" % (i, m.materials[f.material_index].name[:14], d, n.x, n.z, -n.y, len(f.vertices), f.area / .0254 ** 2, q[:, 0].mean(), q[:, 2].mean(), -q[:, 1].mean(), tuple(f.vertices)))
