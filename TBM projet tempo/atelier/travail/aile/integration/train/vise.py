# -*- coding: utf-8 -*-
"""qui est vu a tel pixel d'une vue du CAHIER : -- fichier.blend VUE u,v [u,v ...] (fractions de la largeur 0..1 et de la hauteur 0..1, image 4:3 ... ratio .8)"""
import sys; W_ = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W_ + "commun", W_ + "aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; E = {}
for q in [q for q in A if q.startswith('etat=')]: E = K.lit(q[5:]); A.remove(q)
M = K.etat(**E); e_ = {**K.CLES, **E}
bpy.ops.wm.open_mainfile(filepath=A[0]); w = FA.VUES[A[1]]; V, F, Q = [], [], []; n = 0
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; me.calc_loop_triangles(); c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; g = o['os']; c = K.deforme(g, e_[K.CHAINES[g]['cle']], c, M) if g in K.CHAINES else c @ M[g][:3, :3].T + M[g][:3, 3]; V.append(c)
    for t in me.loop_triangles: F.append(tuple(i + n for i in t.vertices)); p = me.polygons[t.polygon_index]; Q.append((o.name, me.materials[p.material_index].name if me.materials else "?"))
    n += len(c)
V = np.concatenate(V); T = BVHTree.FromPolygons(V.tolist(), F, epsilon=0.0); c0, d0, large = w[:3]; foc = w[3] if len(w) > 3 and isinstance(w[3], (int, float)) else 85; z = Vector(d0).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); C = Vector(c0) + z * large * foc / 36
for q in A[2:]:
    px, py, W, H = (float(k) for k in q.split(",")); u, v = (px + .5) / W - .5, (py + .5 - H / 2) / W; d = (x * u * 36 / foc - y * v * 36 / foc - z).normalized(); p = C; L = []
    for _ in range(4):
        h, nn, i, dist = T.ray_cast(p, d)
        if h is None: break
        L.append("%s [%s] en (%.2f,%.2f,%.2f) %s n(%.2f,%.2f,%.2f)" % (*Q[i], *h, "DOS" if nn.dot(d) > 0 else "face", *nn)); p = h + d * .002
    print(q, " | ".join(L))
