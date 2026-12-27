"""groupes_sens.py -- <blend> NOM : par corps (faces reliees par leurs aretes) : nombre de faces, boite dans H, normale moyenne, bords libres."""
import sys, numpy as np, bpy, bmesh
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; h = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
for nom in A[1].split(","):
    o = bpy.data.objects[nom]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); vu = set(); G = []
    for f0 in bm.faces:
        if f0 in vu: continue
        vu.add(f0); P = [f0]; g = []
        while P:
            f = P.pop(); g.append(f)
            for e in f.edges:
                for k in e.link_faces:
                    if k not in vu: vu.add(k); P.append(k)
        G.append(g)
    print("CORPS", nom, len(G))
    for g in sorted(G, key=lambda g: -sum(f.calc_area() for f in g))[:int(A[2]) if len(A) > 2 else 12]:
        n = h(np.array([f.normal[:] for f in g])); a = np.array([f.calc_area() for f in g]); v = h(np.array([w.co[:] for f in g for w in f.verts])) / IN; lib = sum(len(e.link_faces) == 1 for e in {e for f in g for e in f.edges})
        print("  %4d faces %7.2f po2, boite %s a %s, normale %s, %d bords libres, finitions %s" % (len(g), a.sum() / IN ** 2, np.round(v.min(0), 2).tolist(), np.round(v.max(0), 2).tolist(), np.round((n * a[:, None]).sum(0) / a.sum(), 2).tolist(), lib, sorted({o.data.materials[f.material_index].name for f in g})))
