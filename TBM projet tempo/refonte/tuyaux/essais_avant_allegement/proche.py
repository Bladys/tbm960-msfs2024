"""bl proche.py <blend> points.json sortie.json : objets a moins de R pouces de chaque point (repere avion x, y, s), avec la distance et le point le plus proche."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[-3:]
bl, pts, out = a[0], json.load(open(a[1])), a[2]; IN = .0254
bpy.ops.wm.open_mainfile(filepath=bl); R = {}
dg = bpy.context.evaluated_depsgraph_get(); arbres = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    M = o.matrix_world; me = o.data; V = [M @ v.co for v in me.vertices]
    if not me.polygons: continue
    arbres.append((o.name, BVHTree.FromPolygons(V, [tuple(p.vertices) for p in me.polygons])))
for p in pts:
    x, y, s, r = p[:4]; c = Vector((x * IN, (s + 3.85) * IN, y * IN)); L = []
    for n, t in arbres:
        h = t.find_nearest(c, r * IN)
        if h[0] is not None: q = h[0]; L.append((round(h[3] / IN, 2), n, round(q.x / IN, 2), round(q.z / IN, 2), round(q.y / IN - 3.85, 2)))
    L.sort(); R[str(p)] = L[:9]
json.dump(R, open(out, "w"), indent=0)
for k, L in R.items(): print("PROCHE", k); [print("   ", q) for q in L]
