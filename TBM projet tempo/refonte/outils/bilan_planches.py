# -*- coding: utf-8 -*-
"""Surface, triangles et finesse de texture par planche, module et groupe. blender -b --python bilan_planches.py -- <fichier.blend> [detail=D,C]"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[1:] if "=" in a); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; L = {}; SC = bpy.context.scene
for o in bpy.data.objects:
    if o.type != "MESH" or "atlas" not in o or not len(o.data.polygons): continue
    a = np.empty(len(o.data.polygons)); o.data.polygons.foreach_get("area", a); s = abs(np.linalg.det(np.array(o.matrix_world)[:3, :3])) ** (2 / 3); o.data.calc_loop_triangles(); m2 = float(a.sum() * s)
    uv = o.data.uv_layers.get("UVMap"); px2 = 0.0
    if uv:
        u = np.empty(len(o.data.loops) * 2, np.float32); uv.data.foreach_get("uv", u); u = u.reshape(-1, 2); t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("loops", t); T = u[t.reshape(-1, 3)]; px2 = float(np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).sum() / 2)
    k = (o["atlas"], o.get("module", o.get("groupe", "")), o.get("os", "")); e = L.setdefault(k, [0, 0, 0.0, 0.0, []]); e[0] += 1; e[1] += len(o.data.loop_triangles); e[2] += m2; e[3] += px2; e[4].append((m2, len(o.data.loop_triangles), o.name))
print("cles de scene", [k for k in SC.keys()][:20])
for at in sorted({k[0] for k in L}):
    S = [v for k, v in L.items() if k[0] == at]; m2 = sum(v[2] for v in S); px = sum(v[3] for v in S); print("PLANCHE %s : %d pieces, %d triangles, %.2f m2, remplissage %.0f %%" % (at, sum(v[0] for v in S), sum(v[1] for v in S), m2, 100 * px))
    for k in sorted([k for k in L if k[0] == at], key=lambda k: -L[k][2]):
        v = L[k]; d = (v[3] * 4096 ** 2 / max(v[2], 1e-9)) ** .5 / 1000
        print("   %-16s %-22s %3d pieces %7d t %6.2f m2  %.2f px/mm" % (k[1], k[2], v[0], v[1], v[2], d))
        if at in O.get("detail", "").split(","):
            for m2_, t_, n_ in sorted(v[4], reverse=True)[:12]: print("        %-40s %6d t %6.3f m2" % (n_, t_, m2_))
