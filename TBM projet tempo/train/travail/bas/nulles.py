import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import bpy, cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; H2T = np.linalg.inv(np.array(K.T2H))
for n in A[1:]:
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; c = c @ H2T[:3, :3].T + H2T[:3, 3]
    R = {"COMPAS_BAS": (K.COMPAS_BAS_T,), "COMPAS_HAUT": (K.COMPAS_HAUT_T,)}.get(o["os"]); L = c
    if R: P, G = np.array(R[0]), np.array(K.COMPAS_GENOU_T); s = (G - P) / np.linalg.norm(G - P); w = np.array([0, -s[2], s[1]]); d = c - P * [0, 1, 1]; L = np.stack([c[:, 0], d @ s, d @ w], 1)
    a = np.array([p.area for p in me.polygons]) / IN ** 2
    for i in np.argsort(a)[:4]: v = list(me.polygons[i].vertices); print("NULLE", n, i, "aire %.2e" % a[i], [tuple(np.round(L[k], 3)) for k in v])
    # coques
    lab = np.arange(len(c)); E = np.array([e.vertices[:] for e in me.edges])
    while True:
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); q = lab.copy(); np.minimum.at(q, E[:, 0], m); np.minimum.at(q, E[:, 1], m); q = q[q]
        if (q == lab).all(): break
        lab = q
    f = np.array([lab[p.vertices[0]] for p in me.polygons])
    for l in np.unique(f): k = lab == l; print("COQUE", n, "faces", int((f == l).sum()), "de", np.round(L[k].min(0), 3), "a", np.round(L[k].max(0), 3))
