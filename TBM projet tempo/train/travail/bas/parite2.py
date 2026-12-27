import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas"); import bpy
import cotes_train as K, t31 as T
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
o = bpy.data.objects["BAS_COMPAS_BAS"]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); L = np.linalg.inv(K.T2H @ T.LOC["COMPAS_BAS"]); q = c @ L[:3, :3].T + L[:3, 3]
# composantes connexes
e = np.arange(len(q))
while True:
    m = np.repeat(e[t].min(1), 3); f = e.copy(); np.minimum.at(f, t.ravel(), m); f = f[f]
    if (f == e).all(): break
    e = f
for u in np.unique(e[t[:, 0]]):
    k = e[t[:, 0]] == u; s = np.unique(t[k]); print("COQUE", u, "triangles", int(k.sum()), "lo", np.round(q[s].min(0), 3).tolist(), "hi", np.round(q[s].max(0), 3).tolist())
C = q[t].mean(1); G = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12)
k = (np.abs(q[t][:, :, 1] - .38) < .004).all(1); print("MUR s=.38 :", int(k.sum())); [print("  ", np.round(q[t[i]], 3).tolist(), np.round(G[i], 2).tolist()) for i in np.nonzero(k)[0]]
