import sys
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, bmesh, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n in A[1:]:
    o = bpy.data.objects[n]
    for d in (0, 2e-6):
        b = bmesh.new(); b.from_mesh(o.data)
        if d: bmesh.ops.remove_doubles(b, verts=b.verts, dist=d)
        L = [e for e in b.edges if len(e.link_faces) == 2 and not e.is_contiguous]; B = [e for e in b.edges if len(e.link_faces) == 1]; M = [e for e in b.edges if len(e.link_faces) > 2]
        print(n, "doublons fusionnes" if d else "tel quel", "sommets", len(b.verts), "aretes incoherentes", len(L), "bords", len(B), "plus de 2 faces", len(M))
        for e in L[:12]: a, c = (np.array(v.co) * 1000 for v in e.verts); print("   ", np.round(a, 2), np.round(c, 2), [np.round(np.array(f.normal), 2).tolist() for f in e.link_faces], [round(f.calc_area() * 1e6, 2) for f in e.link_faces])
        b.free()
