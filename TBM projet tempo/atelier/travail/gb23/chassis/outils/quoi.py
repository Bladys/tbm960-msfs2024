import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); import bpy, numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from collections import Counter
bpy.ops.wm.open_mainfile(filepath=sys.argv[i + 1]); V, F, Q = [], [], []
for o in bpy.data.objects:
    if o.type != "MESH" or o.get("module", "") != "chassis": continue
    me = o.data; me.calc_loop_triangles(); k = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; F += [tuple(q + k for q in t.vertices) for t in me.loop_triangles]; Q += [(o.name, t.polygon_index) for t in me.loop_triangles]
B = BVHTree.FromPolygons(V, F); g = np.random.default_rng(3).normal(size=(160, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); me = bpy.data.objects["CHA_SOUDURES"].data
for k in (2, 173, 5, 176, 17, 188, 41, 212):
    p = me.polygons[k]; c, N = p.center, p.normal; C = Counter(); D = []
    for d in g:
        d = Vector(d)
        if d.dot(N) <= .02: continue
        h = B.ray_cast(c + N * 2e-5, d, 3.0); C[Q[h[2]] if h[0] is not None else "ciel"] += 1
        if h[0] is not None: D.append(h[3] * 1000)
    print(k, [round(q * 1000, 1) for q in (c.x, c.z, -c.y)], C.most_common(4), "distance mini %.3f" % min(D or [0]))
