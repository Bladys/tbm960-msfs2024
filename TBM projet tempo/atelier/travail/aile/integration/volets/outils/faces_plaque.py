# -*- coding: utf-8 -*-
# faces de VOLET_PLAQUE_I tournees vers l'interieur de leur propre composante (test de parite par composante), en repere du rail I
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, bmesh, numpy as np, cotes_aile as G
from mathutils import Vector
from mathutils.bvhtree import BVHTree
np.set_printoptions(suppress=True, precision=1, linewidth=200)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
for nom in A[1].split(","):
    o = bpy.data.objects[nom]; k = A[2] if len(A) > 2 else "I"; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.verts.ensure_lookup_table(); bm.normal_update(); vu = set(); n = 0
    for f0 in bm.faces:
        if f0 in vu: continue
        C = [f0]; vu.add(f0)
        for f in C:
            for e in f.edges:
                for g in e.link_faces:
                    if g not in vu: vu.add(g); C.append(g)
        n += 1; V = {v: i for i, v in enumerate({v for f in C for v in f.verts})}; T = BVHTree.FromPolygons([v.co for v in V], [[V[v] for v in f.verts] for f in C]); ouv = sum(1 for e in {e for f in C for e in f.edges} if len(e.link_faces) != 2); L = []; vol = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) / 6 for f in C)
        for f in C:
            if f.calc_area() < 1e-9: continue
            c = f.calc_center_median(); d = (f.normal + Vector((.013, .017, .011))).normalized(); p = c + f.normal * 2e-6; k_ = 0
            for _ in range(60):
                h = T.ray_cast(p, d)
                if h[0] is None: break
                k_ += 1; p = h[0] + d * 2e-6
            if k_ % 2: q = np.array([c.x, c.z, -c.y]) / IN; L.append((G.RAILS[k].sht(q[None])[0], f.calc_area() * 1e6))
        P = np.array([[v.co.x, v.co.z, -v.co.y] for v in V]) / IN; S = G.RAILS[k].sht(P); print(nom, "composante", n, "faces", len(C), "aretes non fermees", ouv, "volume mm3 %.1f" % (vol * 1e9), "boite", S.min(0), S.max(0), "faces rentrantes", len(L))
        for q, a in L[:14]: print("      ", q, "aire mm2 %.2f" % a)
