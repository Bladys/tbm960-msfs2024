# -*- coding: utf-8 -*-
"""Controles du juge : decalcomanies de tole (distance a la peau), etirement et finesse des UV, triangles par objet, aretes libres."""
import sys, os, json, math, collections
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
OB = [o for o in bpy.context.scene.objects if o.type == "MESH" and "os" in o]
mat = lambda o: next((m.name for m in o.data.materials if m), "")
P = {o.name: np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in OB}
def H(p): return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1) / IN          # blender -> H pouces
taille = {}
for o in OB:
    m = next((m for m in o.data.materials if m), None)
    if m and m.use_nodes:
        im = [n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and "ALBD" in n.image.name]
        if im: taille[o.name] = im[0].size[0]
SK = [o for o in OB if mat(o).startswith(("TBM960_AILE", "TBM960_VOILURE")) and "ETIQ" not in mat(o) and "TOLE" not in mat(o)]
V, F, k = [], [], 0
for o in SK:
    if o.get("cote", "") == "d": continue
    me = o.data; me.calc_loop_triangles(); V.append(P[o.name]); F += [[k + i for i in t.vertices] for t in me.loop_triangles]; k += len(P[o.name])
T = BVHTree.FromPolygons(np.concatenate(V).tolist(), F)
print("=== BANDES DE TOLE : distance signee a la peau (mm), negatif = sous la peau")
for o in OB:
    if "TOLE" not in mat(o) and not o.name.startswith("TOLE"): continue
    me = o.data; me.calc_loop_triangles(); p = P[o.name]; D = []
    pts = list(p) + [p[list(t.vertices)].mean(0) for t in me.loop_triangles]
    for x in pts:
        loc, n, i, d = T.find_nearest(Vector(x))
        D.append(d * 1000 * (1 if (Vector(x) - loc).dot(n) >= 0 else -1))
    D = np.array(D); bas = np.where(D < -.15)[0]; haut = np.where(D > 1.0)[0]
    ex = lambda I: np.round(H(np.array([pts[i] for i in I])).mean(0), 1).tolist() if len(I) else None
    print("%-32s tri %5d min %.2f max %.2f med %.2f | sous la peau %d pts %s | flottent %d pts %s" % (o.name, len(me.loop_triangles), D.min(), D.max(), np.median(D), len(bas), ex(bas), len(haut), ex(haut)))
print("=== UV : px/mm median, part des triangles etires (rapport > 4) ou sous .3 px/mm ; aretes libres")
tot = collections.Counter(); R = []
for o in OB:
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); tot[mat(o)] += n
    ed = collections.Counter(tuple(sorted(e)) for f in me.polygons for e in f.edge_keys); libres = sum(1 for c in ed.values() if c == 1)
    if not me.uv_layers or o.name not in taille: R.append((o.name, mat(o), n, None, None, None, libres)); continue
    uv = np.empty(2 * len(me.loops), np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2) * taille[o.name]
    p = P[o.name] * 1000; dens, et, area = [], [], []
    for t in me.loop_triangles:
        a, b, c = p[list(t.vertices)]; ua, ub, uc = uv[list(t.loops)]
        e1, e2 = b - a, c - a; l1 = np.linalg.norm(e1)
        if l1 < 1e-6: continue
        x = e1 / l1; h = e2 - (e2 @ x) * x; lh = np.linalg.norm(h)
        if lh < 1e-6: continue
        M = np.array([[l1, e2 @ x], [0, lh]]); U = np.array([ub - ua, uc - ua]).T
        s = np.linalg.svd(U @ np.linalg.inv(M), compute_uv=False); ar = l1 * lh / 2
        dens.append(math.sqrt(max(s[0] * s[1], 0))); et.append(s[0] / max(s[1], 1e-9)); area.append(ar)
    if not dens: continue
    dens, et, area = map(np.array, (dens, et, area)); w = area / area.sum(); order = np.argsort(dens); med = dens[order][np.searchsorted(np.cumsum(w[order]), .5)]
    R.append((o.name, mat(o), n, round(float(med), 2), round(float(w[et > 4].sum()), 3), round(float(w[dens < .3].sum()), 3), libres, round(float(area.sum() / 1e6), 3)))
for r in sorted(R, key=lambda r: -(r[7] if len(r) > 7 else 0)):
    if len(r) > 7 and (r[7] > .05 or r[4] > .15): print("%-32s %-22s tri %6d  %s px/mm  etires %.0f%%  flous %.0f%%  libres %d  aire %.2f m2" % (r[0], r[1].replace("TBM960_", ""), r[2], r[3], r[4] * 100, r[5] * 100, r[6], r[7]))
print("=== triangles par matiere", dict(tot))
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "uv_t5.json"), "w"))
