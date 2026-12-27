"""situe les coques retournees : centre, taille (mm, repere du rail ou local)"""
import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, file_attente, bpy, numpy as np, bmesh, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for a in A[1:]:
    n, k = a.split(":"); bm = bmesh.new(); bm.from_mesh(bpy.data.objects[n].data); bm.verts.ensure_lookup_table(); vu = set()
    for v0 in bm.verts:
        if v0.index in vu: continue
        pile, isl = [v0], []; vu.add(v0.index)
        while pile:
            v = pile.pop(); isl.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in vu: vu.add(w.index); pile.append(w)
        F = {f for v in isl for f in v.link_faces}; c = isl[0].co; vol = sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in F) / 3
        if vol < 0: P = np.array([G.RAILS[k].sht(np.array([v.co.x, v.co.z, -v.co.y]) / .0254) for v in isl]); print(n, len(F), "faces vol", round(vol * 1e9, 2), "mm3 min", P.min(0).round(1).tolist(), "max", P.max(0).round(1).tolist(), {bpy.data.objects[n].data.materials[f.material_index].name for f in F})
