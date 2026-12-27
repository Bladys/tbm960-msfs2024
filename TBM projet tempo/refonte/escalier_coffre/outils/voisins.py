# Quels objets passent a moins de r pouces d'un point : voisins.py <blend> x,y,a r
import sys; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]
import bpy, mathutils
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[0]); x, y, a = map(float, A[1].split(",")); p = mathutils.Vector((x, -a, y)); r = float(A[2])
for o in bpy.data.objects:
    if o.type != "MESH": continue
    P = [o.matrix_world @ v.co / .0254 for v in o.data.vertices]
    if not P: continue
    T = BVHTree.FromPolygons(P, [tuple(f.vertices) for f in o.data.polygons]); h = T.find_nearest(p, r)
    if h[0] is not None: print("%-28s %.4f in  face %d %s" % (o.name, h[3], h[2], o.data.materials[o.data.polygons[h[2]].material_index].name if o.data.materials else ""))
