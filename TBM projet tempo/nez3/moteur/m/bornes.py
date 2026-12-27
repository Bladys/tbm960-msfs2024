import sys, bpy, numpy as np
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=f); L = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.get("groupe") == "MOTEUR":
            v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]
            v = v / .0254; e = -3.66 + v[:, 1]; L.append((o.name, e.min(), e.max(), np.hypot(v[:, 0], v[:, 2]).max()))
    d = {n: (a, b, r) for n, a, b, r in L}
    print("BORNE", f[-40:]); [print("BORNE", "%-24s e %.2f a %.2f R %.3f" % (n, *d[n])) for n in sorted(d) if n.startswith(("ARBRE", "BRIDE", "CARTER_GAZ", "CARTER_RED", "BOITIER_ACC", "REGULATEUR_CARB", "CONDUIT", "RESERVOIR", "BOUCHON", "CARTER_COMP"))]
