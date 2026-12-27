"""situe les bords ouverts d'un objet (mm, repere du rail)"""
import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, file_attente, bpy, numpy as np, bmesh, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n, k in [a.split(":") for a in A[1:]]:
    o = bpy.data.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); L = []
    for e in bm.edges:
        if len(e.link_faces) != 2: L.append((len(e.link_faces), [np.round(G.RAILS[k].sht(np.array([v.co.x, v.co.z, -v.co.y]) / .0254), 2).tolist() for v in e.verts]))
    print(n, "aretes anormales", len(L)); [print("  ", l) for l in L[:24]]
