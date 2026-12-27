import bpy, sys, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
def tris(n):
    o = bpy.data.objects[n]; m = o.data; m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.array(o.matrix_world); v = (v @ W[:3, :3].T + W[:3, 3]) / .0254; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get("vertices", t); return v[t.reshape(-1, 3)]
def coupe(T, y):
    P = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = T[:, i], T[:, j]; k = (a[:, 1] - y) * (b[:, 1] - y) < 0; f = ((y - a[k, 1]) / (b[k, 1] - a[k, 1]))[:, None]; P.append(a[k] + f * (b[k] - a[k]))
    return np.vstack(P)
noms = [o.name for o in bpy.data.objects if o.type == "MESH" and any(q in o.name for q in ("DERIVE", "DORSAL", "DIRECTION", "ARETE", "QUEUE_", "PLAN"))]; print("NOMS", noms)
for n in noms:
    T = tris(n)
    if T[:, :, 1].max() < 28 or T[:, :, 1].min() > 50: continue
    r = []
    for y in (29, 30, 31, 32, 34, 36, 38, 40, 42, 44, 46, 48):
        P = coupe(T, y); P = P[P[:, 0] > -0.5] if len(P) else P
        r.append("%d: %s" % (y, "a %.1f..%.1f x %.1f..%.1f" % (P[:, 2].min(), P[:, 2].max(), P[:, 0].min(), P[:, 0].max()) if len(P) else "-"))
    print("PIECE", n, " | ".join(r))
