"""facettes suspectes d'une pièce : triangles très plats ou tournés de plus de SEUIL degrés par rapport à leurs voisins ; (x, h, a) en mm
blender -b --python facettes.py -- <fichier.blend> <PIECE> [seuil] [altitude mini mm]"""
import sys, math
import bpy, bmesh, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); S = float(A[2]) if len(A) > 2 else 50; H = float(A[3]) if len(A) > 3 else .35
for nom in A[1].split(","):
    o = bpy.data.objects[nom]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update(); W = np.array(o.matrix_world)
    p = lambda v: (lambda q: (round(q[0] * 1000, 1), round(q[2] * 1000, 1), round(-q[1] * 1000, 1)))(W[:3, :3] @ np.array(v.co) + W[:3, 3]); n = 0
    for f in bm.faces:
        L = max(e.calc_length() for e in f.edges); alt = 2 * f.calc_area() / L * 1000; d = [(math.degrees(e.calc_face_angle(0)), 1 if e.is_convex else -1) for e in f.edges if len(e.link_faces) == 2]; m = min((a for a, _ in d), default=0)
        if (m > S and len(d) == 3) or alt < H: n += 1; print("%s aire %.2f mm2 altitude %.2f mm angles %s" % (nom, f.calc_area() * 1e6, alt, [round(a * s) for a, s in d]), [p(v) for v in f.verts])
    libres = [e for e in bm.edges if len(e.link_faces) == 1]; print(nom, len(bm.faces), "triangles ;", n, "suspects ;", len(libres), "bords libres"); bm.free()
