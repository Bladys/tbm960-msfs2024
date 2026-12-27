# -*- coding: utf-8 -*-
"""faces vues de dos d'un objet dans une vue du CAHIER : -- fichier.blend OBJET VUE [W]"""
import sys; W_ = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W_ + "commun", W_ + "aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; E = [q for q in A if q.startswith('etat=')]; A = [q for q in A if not q.startswith('etat=')]; M = K.etat(**(K.lit(E[0][5:]) if E else {})); bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; w = FA.VUES[A[2]]; W = int(A[3]) if len(A) > 3 else 1600; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; c = c @ M[o['os']][:3, :3].T + M[o['os']][:3, 3]
me.calc_loop_triangles(); F = [tuple(t.vertices) for t in me.loop_triangles]; PI = [t.polygon_index for t in me.loop_triangles]; T = BVHTree.FromPolygons(c.tolist(), F, epsilon=0.0); c0, d0, large = w[:3]; foc = w[3] if len(w) > 3 and isinstance(w[3], (int, float)) else 85; z = Vector(d0).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); C = Vector(c0) + z * large * foc / 36; R = {}
for py in range(int(W * .75)):
    for px in range(W):
        u, v = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * v * 36 / foc - z).normalized(); h, n, i, _ = T.ray_cast(C, d)
        if h is not None and n.dot(d) > 0: R.setdefault(i, []).append(h)
for i, H in sorted(R.items(), key=lambda q: -len(q[1]))[:12]: print("tri", i, "face", PI[i], len(H), "px", np.round(np.mean([tuple(h) for h in H], 0), 2), "normale", np.round(tuple(T.ray_cast(C, (H[0] - C).normalized())[1]), 2), "sommets", [tuple(np.round(c[k], 3)) for k in F[i]])
