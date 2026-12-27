"""croisements réels entre mes propres pièces, au repos (croise.py saute les paires du même groupe) ; et arêtes partagées par plus de deux faces.
blender -b --python croise_interne.py -- <moteur.blend>"""
import sys
import bpy, numpy as np, bmesh
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; P = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or not len(o.data.polygons): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); P.append((o.name, c, t, BVHTree.FromPolygons(c.tolist(), t.tolist())))
    bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges:
        if len(e.link_faces) > 2: a, b = [B[:3, :3] @ np.array(v.co) + B[:3, 3] for v in e.verts]; print("ARETE", o.name, len(e.link_faces), "faces (x, h, a) mm", [(round(q[0] * 1000, 1), round(q[2] * 1000, 1), round(-q[1] * 1000, 1)) for q in (a, b)])
    bm.free()
R = []
for i, (n, c, t, b) in enumerate(P):
    for n2, c2, t2, b2 in P[i + 1:]:
        if (c.min(0) > c2.max(0)).any() or (c2.min(0) > c.max(0)).any(): continue
        L = b.overlap(b2)
        if L: X = np.concatenate([c[t[sorted({a for a, _ in L})]].mean(1), c2[t2[sorted({q for _, q in L})]].mean(1)]); R.append((len(L), n, n2, X.min(0).round().astype(int).tolist(), X.max(0).round().astype(int).tolist()))
for r in sorted(R, reverse=True): print("CROISE %4d %-24s %-24s %s .. %s" % r)
