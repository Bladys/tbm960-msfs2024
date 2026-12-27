# -*- coding: utf-8 -*-
"""Controle du juge : aretes ouvertes, morceaux flottants (distance au reste), boites par piece.  bl mesh.py <fus1.blend>"""
import sys, bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
IN = .0254
objs = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
COMP = []
for o in objs:
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.transform(o.matrix_world); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    seen = set()
    for f0 in bm.faces:
        if f0.index in seen: continue
        st = [f0]; seen.add(f0.index); F = []
        while st:
            f = st.pop(); F.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        V = {v.index: v.co.copy() for f in F for v in f.verts}
        ouv = sum(1 for e in {e for f in F for e in f.edges} if len(e.link_faces) == 1)
        K = {i: n for n, i in enumerate(V)}
        COMP.append((o.name, o.get("module", ""), list(V.values()), [[K[v.index] for v in f.verts] for f in F], ouv, o.get("os", "")))
    bm.free()
P = [np.array(c[2]) for c in COMP]; LO = np.array([p.min(0) for p in P]); HI = np.array([p.max(0) for p in P])
trees = {}


def tree(i):
    if i not in trees: trees[i] = BVHTree.FromPolygons(COMP[i][2], COMP[i][3])
    return trees[i]


print("=== morceaux de porte_cabine sans appui (distance au plus proche voisin > 0.06 in)")
for i, c in enumerate(COMP):
    if c[1] != "porte_cabine" and not c[0].startswith(("PC_", "VERIN_CAB")): continue
    near = np.where(((LO < HI[i] + 2 * IN) & (HI > LO[i] - 2 * IN)).all(1))[0]
    best = 9e9; who = ""
    pts = list(c[2]) + [sum((c[2][k] for k in f), c[2][f[0]] * 0) / len(f) for f in c[3]]
    for j in near:
        if j == i: continue
        t = tree(j)
        d = 9e9
        for p in pts[:: max(1, len(pts) // 250)]:
            q = t.find_nearest(p)
            if q[0] is not None: d = min(d, q[3])
        if d > best: continue
        # aussi les sommets du voisin vers ce morceau
        best = d; who = COMP[j][0]
        if best < .06 * IN: break
    if best > .06 * IN:
        # verification en sens inverse
        t = tree(i)
        for j in near:
            if j == i: continue
            for p in COMP[j][2][:: max(1, len(COMP[j][2]) // 400)]:
                q = t.find_nearest(p)
                if q[0] is not None and q[3] < best: best = q[3]; who = COMP[j][0]
        if best > .06 * IN:
            m = (LO[i] + HI[i]) / 2 / IN
            print("FLOTTE %-26s centre H(x,y,z)=(%.1f, %.1f, %.1f) taille %.2f in  ecart %.3f in  (voisin %s)" % (c[0], m[0], m[2], -m[1], (HI[i] - LO[i]).max() / IN, best / IN if best < 9e8 else -1, who))
print("=== aretes ouvertes par piece porte_cabine")
S = {}
for c in COMP:
    if c[1] == "porte_cabine" or c[0].startswith("PC_"): S[c[0]] = S.get(c[0], 0) + c[4]
for k, v in sorted(S.items(), key=lambda x: -x[1]):
    if v: print("%-28s %d" % (k, v))
print("=== boites (H, pouces) : x, y, z")
for o in objs:
    if o.get("module") == "porte_cabine" or o.name.startswith(("PC_", "VERIN_CAB")):
        p = np.array([o.matrix_world @ v.co for v in o.data.vertices]) / IN; h = np.c_[p[:, 0], p[:, 2], -p[:, 1]]; a, b = h.min(0), h.max(0)
        print("%-28s %6d  x %6.1f %6.1f  y %6.1f %6.1f  z %7.1f %7.1f  %s" % (o.name, len(o.data.polygons), a[0], b[0], a[1], b[1], a[2], b[2], o.get("os", "")))
