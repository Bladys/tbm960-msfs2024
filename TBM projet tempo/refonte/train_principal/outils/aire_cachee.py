# aire_cachee.py <blend> <visibles.npz> <lettre> : part de la planche prise par des ilots que personne ne voit
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); z = np.load(A[1]); tot = cach = plein = 0.0; R = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.get("atlas") != A[2] or o.name not in z.files: continue
    me = o.data; v = z[o.name].astype(bool); nf = len(me.polygons)
    if len(v) != nf: print("autre maillage", o.name, len(v), nf); continue
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(float); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t); T = uv[t.reshape(-1, 3)]; p = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("polygon_index", p); a, b = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; s = np.bincount(p, np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2, nf)
    vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); st = np.empty(nf, np.int32); me.polygons.foreach_get("loop_start", st); tt = np.empty(nf, np.int32); me.polygons.foreach_get("loop_total", tt); fl = np.repeat(np.arange(nf), tt)
    q = np.round(uv * 81920).astype(np.int64); K = np.unique(np.c_[vi, q], axis=0, return_inverse=True)[1].ravel(); lab = np.arange(K.max() + 1)
    while True:
        m = np.minimum.reduceat(lab[K], st); n = lab.copy(); np.minimum.at(n, K, m[fl]); n = n[n]
        if (n == lab).all(): break
        lab = n
    c = np.unique(lab[K[st]], return_inverse=True)[1].ravel(); vus = np.zeros(c.max() + 1, bool); np.logical_or.at(vus, c, v); h = ~vus[c]; tot += s.sum(); cach += s[~v].sum(); plein += s[h].sum(); R.append((s[h].sum(), s[~v].sum(), s.sum(), o.name))
print("dessin total %.3f, faces cachees %.3f, ilots entierement caches %.3f (deux cotes confondus)" % (tot, cach, plein))
for r in sorted(R, reverse=True)[:24]: print("   %-30s ilots caches %.4f  faces cachees %.4f  sur %.4f" % (r[3], *r[:3]))
