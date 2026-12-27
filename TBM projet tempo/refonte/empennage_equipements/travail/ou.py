"""bl ou.py <fichier.blend> NOM,NOM : place des aretes ouvertes, des aretes a plus de deux faces et des sommets seuls (repere H, pouces)"""
import bpy, bmesh, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n in A[1].split(","):
    o = bpy.data.objects[n]; b = bmesh.new(); b.from_mesh(o.data); h = lambda v: tuple(round(x / .0254, 3) for x in (v.co.x, v.co.z, -v.co.y))
    for t, L in (("ouvertes", [e for e in b.edges if len(e.link_faces) == 1]), ("multi", [e for e in b.edges if len(e.link_faces) > 2])):
        if L:
            P = np.array([[h(v) for v in e.verts] for e in L]); print(n, t, len(L), "boite", P.min((0, 1)).round(3), P.max((0, 1)).round(3)); [print("   ", *p) for p in P[:: max(1, len(P) // 6)].tolist()]
    L = [v for v in b.verts if not v.link_faces]
    if L: print(n, "seuls", len(L), [h(v) for v in L[:6]])
    b.free()
