import sys, math; sys.dont_write_bytecode = True
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/"; IN = .0254
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O = {}
for m, noms in (("peau", ("PEAU_AR_V", "PEAU_AR_G", "PEAU_MI_V", "PEAU_MI_G")), ("empennage", ("QUEUE_QUILLE_G",))):
    with bpy.data.libraries.load(B + "travail/modules/mod_%s.blend" % m, link=False) as (s, d): d.objects = [n for n in s.objects if n in noms]
    for o in d.objects: O[o.name] = o
def H(o):
    c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)
T = [BVHTree.FromPolygons(H(o).tolist(), [tuple(p.vertices) for p in o.data.polygons]) for k, o in O.items() if k.startswith("PEAU")]; q = O["QUEUE_QUILLE_G"]; v = H(q); q.data.calc_loop_triangles(); G = {}; n_ = len(v); lab = np.arange(n_)
E = np.zeros(2 * len(q.data.edges), int); q.data.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
while True:
    l2 = lab.copy(); np.minimum.at(l2, E[:, 0], lab[E[:, 1]]); np.minimum.at(l2, E[:, 1], lab[E[:, 0]]); l2 = l2[l2]
    if (l2 == lab).all(): break
    lab = l2
for t in q.data.loop_triangles:
    a, b, c = v[list(t.vertices)]; n = np.cross(b - a, c - a); s = np.linalg.norm(n)
    if s < 1e-6: continue
    n /= s
    for u, w in ((1 / 3, 1 / 3), (.1, .1), (.8, .1), (.1, .8), (.45, .45), (.45, .1), (.1, .45)):
        p = a + (b - a) * u + (c - a) * w; h = min((x for x in (tr.find_nearest(Vector(p), .3) for tr in T) if x[0] is not None), key=lambda x: x[3], default=None)
        if h is None: continue
        e = np.array(h[1]); k = float(np.dot(n, e)); d = float(np.dot(p - np.array(h[0]), e)); g = G.setdefault((lab[t.vertices[0]], "dehors" if k > .5 else "dessous" if k < -.5 else "chant"), []); g.append((d, s / 2, *p))
for (l, c), g in sorted(G.items()):
    g = np.array(g); r = np.abs(g[:, 0]) < .0015; print("coque %5d (%4d sommets) %-8s : %4d points, ecart %.3f..%.3f, mediane %.3f ; a moins de .0015 : %d" % (l, (lab == l).sum(), c, len(g), g[:, 0].min(), g[:, 0].max(), np.median(g[:, 0]), r.sum()), "a %.0f..%.0f y %.1f..%.1f" % (g[r, 4].min(), g[r, 4].max(), g[r, 3].min(), g[r, 3].max()) if r.any() else "")
