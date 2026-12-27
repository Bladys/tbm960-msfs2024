# -*- coding: utf-8 -*-
# detail des faces rentrantes : sommets en repere du rail (mm), et dos visible du dehors de la piece ou non
import sys, math; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, bmesh, numpy as np, cotes_aile as G
from mathutils import Vector
from mathutils.bvhtree import BVHTree
np.set_printoptions(suppress=True, precision=2, linewidth=220)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; H = lambda c: np.array([c.x, c.z, -c.y]) / IN; maxi = int(A[2]) if len(A) > 2 else 12
D = [Vector((math.sqrt(1 - z * z) * math.cos(2.39996 * i), math.sqrt(1 - z * z) * math.sin(2.39996 * i), z)) for i in range(60) for z in [1 - (2 * i + 1) / 60]]
for w in A[1].split(","):
    nom, k = w.split(":"); o = bpy.data.objects[nom]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bm.normal_update(); T = BVHTree.FromBMesh(bm); vu = set(); m = 0
    for f0 in bm.faces:
        if f0 in vu: continue
        C = [f0]; vu.add(f0)
        for f in C:
            for e in f.edges:
                for g in e.link_faces:
                    if g not in vu: vu.add(g); C.append(g)
        E_ = {e for f in C for e in f.edges}
        if any(len(e.link_faces) != 2 for e in E_): continue
        V = {v: i for i, v in enumerate({v for f in C for v in f.verts})}; TC = BVHTree.FromPolygons([v.co for v in V], [[V[v] for v in f.verts] for f in C]); L = []
        for f in C:
            if f.calc_area() < 1e-9: continue
            c = f.calc_center_median(); r = 0
            for dd in ((.013, .017, .011), (-.15, .11, .07), (.09, -.12, .16)):
                d = (f.normal + Vector(dd)).normalized(); p = c + f.normal * 3e-6; k_ = 0
                for _ in range(80):
                    h = TC.ray_cast(p, d)
                    if h[0] is None: break
                    k_ += 1; p = h[0] + d * 3e-6
                r += k_ % 2
            if r >= 2:
                dos = sum(1 for d in D if d.dot(f.normal) < -.05 and T.ray_cast(c - f.normal * 3e-6, d)[0] is None); L.append((f.calc_area() * 1e6, dos, [G.RAILS[k].sht(H(v.co)[None])[0] for v in f.verts], H(c)))
        L.sort(key=lambda z: -z[0]); m += len(L)
        for a, dos, q, c in L[:maxi]: print("RENTRE", nom, "aire %.2f mm2, dos vu du dehors par %d rayons sur 60, H" % (a, dos), c, "sommets", *q)
    print("BILAN", nom, m)
