# -*- coding: utf-8 -*-
# toutes les pieces dont le nom commence par ... : composantes FERMEES dont des faces rentrent (parite), ou de volume negatif ; composantes ouvertes : aire et boite
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
np.set_printoptions(suppress=True, precision=2, linewidth=200)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; P = tuple(A[1].split(",")); H = lambda c: np.array([c.x, c.z, -c.y]) / IN; tot = [0, 0]
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith(P) or o.get("cote", "g") not in ("", "g"): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bm.normal_update(); vu = set(); n = nf = 0; dit = []
    for f0 in bm.faces:
        if f0 in vu: continue
        C = [f0]; vu.add(f0)
        for f in C:
            for e in f.edges:
                for g in e.link_faces:
                    if g not in vu: vu.add(g); C.append(g)
        n += 1; E_ = {e for f in C for e in f.edges}; ouv = sum(1 for e in E_ if len(e.link_faces) == 1); multi = sum(1 for e in E_ if len(e.link_faces) > 2); mal = sum(1 for e in E_ if len(e.link_faces) == 2 and not e.is_contiguous); V = {v: i for i, v in enumerate({v for f in C for v in f.verts})}
        if mal: q = [H((e.verts[0].co + e.verts[1].co) / 2) for e in E_ if len(e.link_faces) == 2 and not e.is_contiguous]; dit.append("aretes ou le sens change %d, ex %s" % (mal, q[0]))
        if ouv or multi: continue
        nf += 1; T = BVHTree.FromPolygons([v.co for v in V], [[V[v] for v in f.verts] for f in C]); vol = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) / 6 for f in C); L = []
        for f in C:
            if f.calc_area() < 5e-8: continue
            c = f.calc_center_median(); r = 0
            for dd in ((.013, .017, .011), (-.15, .11, .07), (.09, -.12, .16)):
                d = (f.normal + Vector(dd)).normalized(); p = c + f.normal * 3e-6; k_ = 0
                for _ in range(80):
                    h = T.ray_cast(p, d)
                    if h[0] is None: break
                    k_ += 1; p = h[0] + d * 3e-6
                r += k_ % 2
            if r >= 2: L.append((f.calc_area() * 1e6, H(c)))
        if L or vol < 0: L.sort(key=lambda z: -z[0]); a = sum(z[0] for z in L); dit.append("fermee, %d faces, volume %.1f mm3 : %d rentrantes, %.1f mm2, pire %s" % (len(C), vol * 1e9, len(L), a, L[0][1] if L else ""))
    tot[0] += n; tot[1] += nf
    for d in dit: print("SENS", o.name.ljust(30), d)
print("pieces lues ; composantes", tot[0], "dont fermees", tot[1])
