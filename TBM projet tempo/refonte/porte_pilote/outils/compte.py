# compte triangles, sommets (coins distincts : position, normale, uv) par piece d'un module dans un fus1.blend
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); MOD = A[1]; T = S = 0; L = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.get("module") != MOD: continue
    me = o.data; me.calc_loop_triangles(); t = len(me.loop_triangles); n = len(me.loops)
    if not n: continue
    v = np.empty(n, int); me.loops.foreach_get("vertex_index", v); no = np.empty(3 * n, np.float32); me.corner_normals.foreach_get("vector", no); u = np.empty(2 * n, np.float32); l = me.uv_layers.get("UVMap") or me.uv_layers[0]; l.data.foreach_get("uv", u)
    q = np.c_[v, np.round(no.reshape(-1, 3) * 500), np.round(u.reshape(-1, 2) * 40960)].astype(np.int64); s = len(np.unique(q, axis=0)); L.append((t, s, o.name, o.get("atlas"), o.get("os"), o.get("detail", ""), o.get("densite", 1.0))); T += t; S += s
for t, s, n, a, g, d, k in sorted(L, reverse=True): print("%6d tri %6d som %.2f  %-24s %s %-14s %s %s" % (t, s, s / max(t, 1), n, a, g, d, k))
print("TOTAL %d triangles %d sommets %.2f" % (T, S, S / max(T, 1)))
