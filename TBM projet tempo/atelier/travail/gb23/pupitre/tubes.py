# tubes des arceaux au droit des silentblocs, et tout ce qui occupe la place autour : blender --background --python tubes.py -- <blend> <CO> <FD>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[0]); T = {}
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_"): continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000; o.data.calc_loop_triangles(); t = [tuple(q.vertices) for q in o.data.loop_triangles]; T[o.name] = (c, BVHTree.FromPolygons(c.tolist(), t))
def touche(n, p, d): r = T[n][1].ray_cast(Vector(p), Vector(d)); return None if r[0] is None else np.round(np.array(r[0]), 1)
for n in ("CHA_ARCEAU_AV", "CHA_ARCEAU_AR"):
    c = T[n][0]; print("TUBE", n, "boîte", np.round(c.min(0), 1), np.round(c.max(0), 1))
    for x in (-110, -82, -60, 0, 60, 81, 95):
        ac = 81 if n.endswith("AV") else -262; h = touche(n, (x, 700, ac), (0, -1, 0)); b = touche(n, (x, 500, ac), (0, 1, 0))
        if h is None: print("TUBE   x %d : rien au-dessus de a %d" % (x, ac)); continue
        m = (h[1] + (b[1] if b is not None and b[1] < h[1] else h[1] - 28)) / 2; av, ar = touche(n, (x, m, ac + 60), (0, 0, -1)), touche(n, (x, m, ac - 60), (0, 0, 1)); print("TUBE   x %4d : dessus h %.1f, dessous %s, a %s .. %s à h %.1f" % (x, h[1], b[1] if b is not None else None, ar[2] if ar is not None else None, av[2] if av is not None else None, m))
for nom, (x0, x1, h0, h1, a0, a1) in dict(AV=(-105, 105, 575, 640, 60, 100), AR=(-105, 105, 560, 640, -290, -236)).items():
    for n, (c, _) in sorted(T.items()):
        m = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > h0) & (c[:, 1] < h1) & (c[:, 2] > a0) & (c[:, 2] < a1)
        if m.any() and not n.startswith("PUP_"): q = c[m]; print("PLACE %s %-24s x %.0f..%.0f h %.0f..%.0f a %.0f..%.0f" % (nom, n, *np.ravel(np.stack([q.min(0), q.max(0)], 1))))
