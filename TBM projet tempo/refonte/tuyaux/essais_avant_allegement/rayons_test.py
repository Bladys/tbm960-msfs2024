"""bl rayons_test.py <blend> <rayons.json : [[x,y,s],[dx,dy,ds],longueur,rayon_du_tube]> : premier objet touche par un faisceau de 9 rayons paralleles"""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0]); B = {}
sauf = A[2].split(",") if len(A) > 2 else []
for o in bpy.data.objects:
    if o.type == "MESH" and len(o.data.polygons) and o.name not in sauf: M = o.matrix_world; B[o.name] = BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
for p, d, L, r in json.load(open(A[1])):
    P = Vector((p[0] * IN, (p[2] + 3.85) * IN, p[1] * IN)); D = Vector((d[0], d[2], d[1])).normalized(); t = D.orthogonal().normalized(); w = D.cross(t); R = []
    for k in range(9):
        q = P + ((t * math.cos(k * math.pi / 4) + w * math.sin(k * math.pi / 4)) * r * IN if k else Vector()); m = None
        for n, b in B.items():
            h = b.ray_cast(q, D, L * IN)
            if h[0] is not None and (m is None or h[3] < m[0]): m = (h[3], n, tuple(round(c / IN, 2) for c in (h[0][0], h[0][2])) + (round(h[0][1] / IN - 3.85, 2),), tuple(round(c, 2) for c in h[1]))
        R.append((round(m[0] / IN, 2), m[1], m[2], m[3]) if m else None)
    print("RAYON", p, d, "centre :", R[0]); print("      bords :", [(e[0], e[1]) if e else None for e in R[1:]])
