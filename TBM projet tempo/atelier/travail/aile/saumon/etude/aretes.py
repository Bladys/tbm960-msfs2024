# aretes vives et bords des objets du module, en pouces (x, y, a) -> npz, pour les superposer aux photos
import bpy, sys, numpy as np, math
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); D = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; co = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]; X = co[:, [0, 2, 1]] / .0254 * [1, 1, -1]
    # sommets confondus
    k = np.round(X / 2e-3).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); E = {}
    for p in me.polygons:
        v = [int(inv[i]) for i in p.vertices]; n = np.array(p.normal)
        for i in range(len(v)):
            e = tuple(sorted((v[i], v[(i + 1) % len(v)])))
            if e[0] != e[1]: E.setdefault(e, []).append((n, int(p.vertices[i]), int(p.vertices[(i + 1) % len(v)])))
    L = []
    for e, f in E.items():
        if len(f) == 1 or min(float(f[0][0] @ g[0]) for g in f[1:]) < math.cos(math.radians(28)): L.append([X[f[0][1]], X[f[0][2]]])
    if L: D[o.name] = np.array(L, np.float32)
np.savez(a[1], **D); print("ARETES", {k: len(v) for k, v in D.items()})
