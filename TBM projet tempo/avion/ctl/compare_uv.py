# compare deux fus1.blend : objets, sommets deplaces, UV deplacees, finitions changees, par atlas
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; R = []
for f in A[:2]:
    bpy.ops.wm.open_mainfile(filepath=f); D = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        m = o.data; V = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", V); L = {}
        for u in m.uv_layers: a = np.empty(len(m.loops) * 2, np.float32); u.data.foreach_get("uv", a); L[u.name] = a.reshape(-1, 2)
        mi = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("material_index", mi); nt = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("loop_total", nt)
        D[o.name] = (V.reshape(-1, 3) / .0254, L, mi, nt, [s.material.name if s.material else None for s in o.material_slots], o.get("atlas"), np.array(o.matrix_world))
    R.append(D)
a, b = R; print("OBJETS", len(a), len(b), "absents", sorted(set(a) - set(b)), "nouveaux", sorted(set(b) - set(a)))
bilan = {}
for n in sorted(set(a) & set(b)):
    x, y = a[n], b[n]; t = []
    if len(x[0]) != len(y[0]) or len(x[2]) != len(y[2]): t.append(f"taille {len(x[0])}->{len(y[0])} sommets, {len(x[2])}->{len(y[2])} faces")
    else:
        d = np.linalg.norm(x[0] - y[0], axis=1); q = d > 1e-4
        if q.any(): t.append(f"{q.sum()} sommets deplaces, au plus {d.max():.3f} in")
        if (x[2] != y[2]).any(): t.append("finitions changees")
    for k in x[1]:
        if k not in y[1]: t.append(f"couche {k} absente"); continue
        if len(x[1][k]) != len(y[1][k]): t.append(f"UV {k} : {len(x[1][k])}->{len(y[1][k])}"); continue
        e = np.abs(x[1][k] - y[1][k]).max(1); q = e > 1e-5
        if q.any(): t.append(f"UV {k} : {q.sum()} sur {len(q)} deplacees, au plus {e.max():.4f}")
    if x[4] != y[4]: t.append("materiaux differents")
    if t: print("DIFF", n, y[5], " ; ".join(t)); bilan[y[5]] = bilan.get(y[5], 0) + 1
print("BILAN par atlas", bilan)
