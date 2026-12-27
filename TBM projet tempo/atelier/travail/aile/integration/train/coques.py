# -*- coding: utf-8 -*-
"""coques d'un objet : nombre de faces, aretes de bord, volume signe, boite. blender -b --python coques.py -- fichier.blend OBJET [OBJET...]"""
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy, bmesh, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for nom in A[1:]:
    o = bpy.data.objects[nom]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.verts.ensure_lookup_table(); vu = set(); print("==", nom, len(bm.faces), "faces")
    for f0 in bm.faces:
        if f0 in vu: continue
        pile = [f0]; vu.add(f0); g = []; bord = 0; mal = 0
        while pile:
            f = pile.pop(); g.append(f)
            for l in f.loops:
                e = l.edge; bord += len(e.link_faces) == 1; mal += len(e.link_faces) > 2
                if len(e.link_faces) == 2:
                    a, b = e.link_loops; mal += a.vert == b.vert
                for h in e.link_faces:
                    if h not in vu: vu.add(h); pile.append(h)
        P = np.array([[v.co.x, v.co.z, -v.co.y] for f in g for v in f.verts]) / .0254; vol = 0
        for f in g:
            q = [np.array([v.co.x, v.co.z, -v.co.y]) / .0254 for v in f.verts]
            for i in range(1, len(q) - 1): vol += np.dot(q[0] - P[0], np.cross(q[i] - P[0], q[i + 1] - P[0])) / 6
        print("  %5d faces  bord %4d  mal %4d  volume %9.4f  %s .. %s" % (len(g), bord, mal, vol, np.round(P.min(0), 2), np.round(P.max(0), 2)))
