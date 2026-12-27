import sys, numpy as np, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith(A[1] if len(A) > 1 else "BAS_"): continue
    me = o.data; n = len(me.polygons)
    if not me.uv_layers: print("UV", o.name, "aucune couche"); continue
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); l = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", l); l = l.reshape(-1, 3)
    for u in me.uv_layers:
        w = np.empty(len(me.loops) * 2); u.data.foreach_get("uv", w); w = w.reshape(-1, 2); a3 = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2 / .0254 ** 2; p, q = w[l[:, 1]] - w[l[:, 0]], w[l[:, 2]] - w[l[:, 0]]; s = (p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]) / 2; a2 = np.abs(s)
        r = np.sqrt(a2 / np.maximum(a3, 1e-12)); med = np.median(r); nul = (r < med * .1) & (a3 > 1e-4); fort = r > med * 3
        print("UV %-22s %-8s tri %5d  nuls %4d (aire %.3f sur %.1f)  etires>3x %4d  retournes %4d  min %.3g max %.3g" % (o.name, u.name, len(t), nul.sum(), a3[nul].sum(), a3.sum(), fort.sum(), (s < 0).sum(), w.min(), w.max()))
        if nul.any() and nul.sum() < 400:
            c = v[t[nul]].mean(1) / .0254; print("     zone nulle : centre", np.round(c.mean(0), 2), "etendue", np.round(np.ptp(c, 0), 2))
