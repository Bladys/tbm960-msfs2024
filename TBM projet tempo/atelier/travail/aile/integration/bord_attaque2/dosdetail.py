# -*- coding: utf-8 -*-
"""dosdetail.py ens.blend OBJET centre=x,y,a r=.. dir=x,y,a cote=g : carte texte des premieres faces touchees : '#' face de l'objet, 'X' dos de l'objet, '.' autre piece, 'x' autre vue de dos"""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; COTE = "g"
if A[-1].startswith("cote="): COTE = A.pop()[5:]
IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0]); M = K.etat(**FA.CLES); V, T, I, NOM, F = [], [], [], [], []; nv = 0
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE_") or o.get("cote", "") not in ("", COTE): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; s = o["os"]
    if s in M: m = np.asarray(M[s]); c = c @ m[:3, :3].T + m[:3, 3]
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); f = np.zeros(len(me.loop_triangles), int); me.loop_triangles.foreach_get("material_index", f)
    if np.linalg.det(B[:3, :3]) < 0: t = t[:, ::-1]
    V.append(c); T.append(t + nv); I.append(np.full(len(t), len(NOM))); F += [me.materials[k].name if k < len(me.materials) and me.materials[k] else "?" for k in f]; nv += len(c); NOM.append(o.name)
V, T, I = np.concatenate(V), np.concatenate(T), np.concatenate(I); b = BVHTree.FromPolygons(V.tolist(), T.tolist())
for spec in A[1:]:
    nom, c, r, d = spec.split("/"); c = Vector([float(q) for q in c.split(",")]); r = float(r); d = Vector([float(q) for q in d.split(",")]).normalized(); x = Vector((0, 1, 0)).cross(d); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = d.cross(x); N = 44; vus = {}
    print("==", nom, tuple(round(q, 2) for q in c), "r", r, "dir", tuple(round(q, 2) for q in d))
    for j in range(N // 2):
        l = ""
        for i in range(N):
            P = c + x * (r * (2 * (i + .5) / N - 1)) + y * (r * (1 - 2 * (j + .5) / (N // 2))) + d * (r + 30); h = b.ray_cast(P, -d)
            if h[0] is None: l += " "; continue
            k = int(I[h[2]]); dos = h[1].dot(d) < 0; mien = NOM[k] == nom; l += ("X" if dos else "#") if mien else ("x" if dos else ".")
            if dos and mien:
                t = V[T[h[2]]]; vus.setdefault(int(h[2]), [0, F[h[2]], t.round(3).tolist(), tuple(round(q, 2) for q in h[1])])[0] += 1
        print("  |" + l + "|")
    for k, v in sorted(vus.items(), key=lambda z: -z[1][0])[:6]: print("   tri", k, v)
