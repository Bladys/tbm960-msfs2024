# -*- coding: utf-8 -*-
"""Essai de la soudure des normales : bl essai_soude.py <train1.blend>"""
import bpy, sys, math, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def lis(c, a, k, t=np.float32): v = np.empty(len(c) * k, t); c.foreach_get(a, v); return v.reshape(-1, k) if k > 1 else v
def soude(N, vi, aire, angle):
    M = N.copy(); actif = np.ones(len(vi), bool); z = math.cos(math.radians(angle)); nv = vi.max() + 1
    while actif.any():
        i = np.nonzero(actif)[0]; i = i[np.lexsort((-aire[i], vi[i]))]; p = np.r_[True, vi[i][1:] != vi[i][:-1]]; rep = np.zeros(nv, int); rep[vi[i][p]] = i[p]; k = i[(N[i] * N[rep[vi[i]]]).sum(1) >= z]
        R = np.stack([np.bincount(vi[k], N[k, a] * aire[k], nv) for a in range(3)], 1); M[k] = R[vi[k]]; actif[k] = False
    return M / np.maximum(np.linalg.norm(M, axis=1), 1e-12)[:, None]
T = {}; G = {}
for o in bpy.data.objects:
    if o.type != "MESH" or "atlas" not in o or o["atlas"] not in "TSRLV" or o.name.startswith(("CACHE_", "ETIQUETTE")): continue
    me = o.data; me.calc_loop_triangles()
    if not len(me.polygons): continue
    co = np.round(lis(me.vertices, "co", 3) / .0254 * 2000).astype(np.int64); vi0 = lis(me.loops, "vertex_index", 1, np.int32); _, w = np.unique(co, axis=0, return_inverse=True); vi = w.ravel()[vi0]; N = lis(me.corner_normals, "vector", 3).astype(float); uv = lis((me.uv_layers.get("UVMap2") or me.uv_layers.active).data, "uv", 2); lt = lis(me.polygons, "loop_total", 1, np.int32); ai = np.repeat(lis(me.polygons, "area", 1), lt).astype(float) + 1e-12
    n = len(me.loop_triangles); mi = np.repeat(lis(me.polygons, "material_index", 1, np.int32), lt)
    def points(M): return len(np.unique(np.c_[vi, np.round(M * 500).astype(np.int64), np.round(uv * 16384).astype(np.int64)], axis=0)), len(np.unique(np.c_[vi, np.round(M * 500).astype(np.int64)], axis=0))
    r = [n, *points(N)] + [x for a in (8, 14, 20, 30) for x in points(soude(N, vi, ai, a))]; T[o.name] = r; G.setdefault("champ" if o.get("normales") == "champ" else "autres", []).append(r)
print("colonnes : triangles, points, points sans image ; puis la meme chose a 8, 14, 20, 30 degres")
for g, L in list(G.items()) + [("TOTAL", list(T.values()))]: s = np.sum(L, 0); print("%-8s %7d  " % (g, s[0]) + "  ".join("%.3f/%.3f" % (s[i] / s[0], s[i + 1] / s[0]) for i in range(1, len(s), 2)))
for n, r in sorted(T.items(), key=lambda e: -e[1][1])[:45]: print("%-24s %6d  " % (n, r[0]) + "  ".join("%.2f/%.2f" % (r[i] / r[0], r[i + 1] / r[0]) for i in range(1, len(r), 2)))
