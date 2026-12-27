# x minimal balaye par l'escalier au ras du plancher, par tranche de a : blender --background --python enveloppe.py -- escalier.blend
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, mouvement_fus as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); P = {}
for o in bpy.context.scene.objects:
    if o.type != "MESH" or not str(o.get("os", "")).startswith("ESC"): continue
    me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = (c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]
    t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); T = H[t.reshape(-1, 3)]; L = []
    for a, b, c_ in T:
        n = int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c_ - a), np.linalg.norm(c_ - b)) / .12)); n = min(max(n, 1), 60); i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); k = i + j <= n; u, v = i[k] / n, j[k] / n; L.append(a + u[:, None] * (b - a) + v[:, None] * (c_ - a))
    P.setdefault(o["os"], []).append(np.concatenate(L))
P = {k: np.concatenate(v) for k, v in P.items()}; A = np.arange(-218, -198.9, 1.0)
for y0, y1 in ((-17.0, -13.8), (-13.8, -12.4)):
    R = np.full(len(A), 99.0); Q = np.zeros(len(A))
    for e in [0] + list(np.linspace(.56, .76, 41)):
        S = K.etat(cabine=float(e))
        for g, p in P.items():
            h = p @ S[g][:3, :3].T + S[g][:3, 3]; h = h[(h[:, 1] > y0) & (h[:, 1] < y1)]; k = np.clip(np.round(h[:, 2] - A[0]).astype(int), 0, len(A) - 1)
            for i in np.unique(k):
                m = h[k == i][:, 0].min()
                if m < R[i]: R[i] = m; Q[i] = e
    print("ENV y %.1f a %.1f :" % (y0, y1), "  ".join("%d:%.2f(%.2f)" % (a, r, q) for a, r, q in zip(A, R, Q) if r < 90))
