# -*- coding: utf-8 -*-
"""Triangles et sommets par piece d'un fus1.blend (construit). bl mesure.py <fus1.blend> <sortie.json> [modules=a,b] [noms=ISSUE_]
sommets de jeu : couples distincts (position, normale, UV), comme dans le fichier compile."""
import sys, json, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); O = dict(a.split("=", 1) for a in A[2:]); MOD = O.get("modules", "").split(",") if O.get("modules") else None; NO = tuple(O["noms"].split(",")) if O.get("noms") else None
def lis(c, p, k, t=np.float32):
    a = np.zeros(len(c) * k, t); c.foreach_get(p, a); return a.reshape(-1, k) if k > 1 else a
R = {}
for o in bpy.data.objects:
    if o.type != "MESH" or (MOD and o.get("module") not in MOD) or (NO and not o.name.startswith(NO)): continue
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles)
    if not n: continue
    vi = lis(me.loops, "vertex_index", 1, np.int32); nn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", nn); nn = nn.reshape(-1, 3); uv = lis(me.uv_layers["UVMap"].data, "uv", 2) if "UVMap" in me.uv_layers else np.zeros((len(vi), 2)); q = np.concatenate([vi[:, None], np.round(nn / .02).astype(np.int64), np.round(uv / 1e-4).astype(np.int64)], 1); s = len(np.unique(q, axis=0)); aire = float(sum(p.area for p in me.polygons)) / .0254 ** 2
    R[o.name] = dict(module=o.get("module"), os=o.get("os"), atlas=o.get("atlas"), tri=n, som=s, pos=len(me.vertices), aire=round(aire, 1), fin=[m.name for m in me.materials], niv=o.get("niv", 0), dens=o.get("densite", 1.0))
json.dump(R, open(A[1], "w"), indent=0, ensure_ascii=False)
par = {}
for n, d in R.items():
    k = (d["module"], d["atlas"]); q = par.setdefault(k, [0, 0, 0, 0.0]); q[0] += 1; q[1] += d["tri"]; q[2] += d["som"]; q[3] += d["aire"]
for k in sorted(par, key=str): print("module %-14s planche %s : %3d pieces %7d triangles %7d sommets  %8.0f po2" % (k[0], k[1], *par[k]))
tot = {}
for (m, a), q in par.items(): t = tot.setdefault(m, [0, 0]); t[0] += q[1]; t[1] += q[2]
for m, t in tot.items(): print("TOTAL %-14s %7d triangles %7d sommets  %.2f" % (m, *t, t[1] / t[0]))
