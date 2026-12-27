import sys, numpy as np, bpy
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); import cotes_train as K
def repere(P, G):
    s = np.array(G, float) - np.array(P, float); L = np.linalg.norm(s); s /= L; z = np.array([0, -s[2], s[1]]); x = np.array([1.0, 0, 0]); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(z, x) if np.dot(np.cross(z, x), s) > 0 else -np.cross(z, x); M[:3, 2] = z; M[:3, 3] = P; return M
for nom, P in (("BAS_COMPAS_BAS", K.COMPAS_BAS_T), ("BAS_COMPAS_HAUT", K.COMPAS_HAUT_T)):
    o = bpy.data.objects[nom]; me = o.data; I = np.linalg.inv(np.array(K.T2H) @ repere(P, K.COMPAS_GENOU_T)); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); m = np.array(o.matrix_world); v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / .0254; v = v @ I[:3, :3].T + I[:3, 3]
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); l = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", l); l = l.reshape(-1, 3); w = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", w); w = w.reshape(-1, 2)
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); a3 = np.linalg.norm(n, axis=1) / 2; n /= np.maximum(2 * a3, 1e-12)[:, None]; p, q = w[l[:, 1]] - w[l[:, 0]], w[l[:, 2]] - w[l[:, 0]]; a2 = np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]) / 2; r = np.sqrt(a2 / np.maximum(a3, 1e-12)); nul = np.nonzero((r < np.median(r) * .1) & (a3 > 1e-6))[0]
    c = v[t].mean(1)
    for i in nul: print("N %s c %s n %s aire %.4f r %.3f uv %s" % (nom[11:], np.round(c[i], 2), np.round(n[i], 2), a3[i], r[i] / np.median(r), np.round(w[l[i, 0]], 3)))
