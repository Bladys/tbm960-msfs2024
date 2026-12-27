"""sens des faces des maillages ouverts (pavés, vis, nid d'abeilles, diodes) : chaque morceau doit tourner ses faces vers le dehors, vu du milieu de son bord noyé"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, bmesh, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); tot = mal = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or o.get("module") not in (None, "chassis"): continue
    b = bmesh.new(); b.from_mesh(o.data); vus = set(); n = m = 0
    if any(e.is_boundary for e in b.edges):
        for f in b.faces:
            if f.index in vus: continue
            pile, comp = [f], []; vus.add(f.index)
            while pile:
                g = pile.pop(); comp.append(g)
                for e in g.edges:
                    for h in e.link_faces:
                        if h.index not in vus: vus.add(h.index); pile.append(h)
            bord = {v for g in comp for e in g.edges if e.is_boundary for v in e.verts}
            if not bord: continue
            c = np.mean([np.array(v.co) for v in bord], 0); q = sum(g.calc_area() * float(np.array(g.normal) @ (np.array(g.calc_center_median()) - c)) for g in comp); n += 1; m += q <= 0
        print("SENS %-28s %4d morceaux ouverts, %d retournes" % (o.name, n, m)); tot += n; mal += m
    b.free()
print("SENS total %d morceaux, %d retournes" % (tot, mal))
