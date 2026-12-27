"""bords_libres.py -- <blend> NOM[,NOM] [min=.05] : aretes qui n'ont qu'une face (piece dite fermee), groupees par boucle : longueur, boite dans H."""
import sys, numpy as np, bpy, bmesh
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; O = dict(a.split("=") for a in A[2:])
for nom in A[1].split(","):
    o = bpy.data.objects[nom]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); E = {e for e in bm.edges if len(e.link_faces) == 1}; vu = set(); G = []
    for e0 in E:
        if e0 in vu: continue
        vu.add(e0); P = [e0]; g = []
        while P:
            e = P.pop(); g.append(e)
            for v in e.verts:
                for k in v.link_edges:
                    if k in E and k not in vu: vu.add(k); P.append(k)
        G.append(g)
    print("BORDS", nom, "ouvert", o.get("ouvert"), len(G), "boucles, faces", len(bm.faces), "aretes a 3 faces et plus", sum(len(e.link_faces) > 2 for e in bm.edges))
    for g in sorted(G, key=lambda g: -sum(e.calc_length() for e in g))[:14]:
        v = np.array([w.co[:] for e in g for w in e.verts]) / IN; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); print("  %3d aretes %7.2f in, %s a %s" % (len(g), sum(e.calc_length() for e in g) / IN, np.round(v.min(0), 2).tolist(), np.round(v.max(0), 2).tolist()))
