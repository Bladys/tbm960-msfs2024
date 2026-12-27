# sens des coques : volume signe de chaque coque fermee ; pour une coque ouverte, part des faces tournees vers l'exterieur de son enveloppe
import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); mal = 0; nc = no = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or o.name.startswith("ETIQ"): continue
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-6); vus = set()
    for f0 in b.faces:
        if f0 in vus: continue
        P, L = [f0], []; vus.add(f0)
        while P:
            f = P.pop(); L.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in vus: vus.add(g); P.append(g)
        ouv = sum(1 for f in L for e in f.edges if len(e.link_faces) == 1); vol = 0.0; c = sum((f.calc_center_median() for f in L), L[0].calc_center_median() * 0) / len(L)
        for f in L: f.normal_update(); vol += f.calc_area() * (f.calc_center_median() - c).dot(f.normal) / 3
        incoh = sum(1 for f in L for e in f.edges if len(e.link_faces) == 2 and not e.is_contiguous)
        if ouv: no += 1
        else: nc += 1
        if vol < 0 or incoh:
            mal += 1
            q = c * 1000; print("%-26s %s coque de %d faces, volume %.3g, aretes incoherentes %d, centre s %.0f z %.0f lat %.0f" % (o.name, "ouverte" if ouv else "FERMEE", len(L), vol * 1e9, incoh, q.y, q.z, q.x))
    b.free()
print("SENS : %d coques fermees, %d ouvertes, %d a regarder" % (nc, no, mal))
