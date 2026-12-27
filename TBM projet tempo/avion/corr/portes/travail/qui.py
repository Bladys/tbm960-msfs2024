import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; P = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o["os"] in ("PORTE_CABINE", "PC_LEVIER_INT", "PC_LEVIER_EXT", "PC_REPERES"): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t) and (c.min(0) < [27, 3, -230]).all() and (c.max(0) > [14, -19, -242]).all(): P.append((o.name, BVHTree.FromPolygons(c.tolist(), t.tolist())))
ce = Vector((21.4, -7.3, -238.4)); z = Vector((.8, .2, .6)).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x)
for j in range(9):
    L = []
    for i in range(12):
        u, v = (i - 5.5) / 12 * 6, (4 - j) / 9 * 4.5; o = ce + x * u + y * v + z * 14; m = None
        # perspective ignoree : axe parallele
        for n, b in P:
            h = b.ray_cast(o, -z)
            if h[0] is not None and (m is None or h[3] < m[0]): m = (h[3], n, h[0])
        L.append("%s" % (m[1][:14] if m else "-"))
    print(" ".join("%-14s" % k for k in L))
for u, v in ((.15, 0), (.4, 0), (.15, -1.2), (.5, -1.5), (.3, 1.0)):
    o = ce + x * u + y * v + z * 14; m = None
    for n, b in P:
        h = b.ray_cast(o, -z)
        if h[0] is not None and (m is None or h[3] < m[0]): m = (h[3], n, h[0])
    print(u, v, m[1], tuple(round(k, 2) for k in m[2]))
