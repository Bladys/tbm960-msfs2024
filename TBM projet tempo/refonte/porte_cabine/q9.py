import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN = .0254
np.set_printoptions(precision=2, suppress=True, linewidth=180)
for nom in a[1].split(","):
    o = bpy.data.objects[nom]; me = o.data; n = len(me.vertices); co = np.empty(3 * n); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / IN; H = np.c_[co[:, 0], co[:, 2], -co[:, 1]]
    m = len(me.loops); v = np.empty(m, int); me.loops.foreach_get("vertex_index", v); N = np.empty(3 * m); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]
    P = [p for p in me.polygons]; deb = np.array([p.loop_start for p in P]); ar = np.array([p.area for p in P]) / IN ** 2; F = np.array([p.normal[:] for p in P]); F = np.c_[F[:, 0], F[:, 2], -F[:, 1]]; c = np.array([H[v[d:d + 3]].mean(0) for d in deb])
    k = np.array([[np.degrees(np.arccos(np.clip(N[d + i] @ F[j], -1, 1))) for i in range(3)] for j, d in enumerate(deb)]); mx = k.max(1); e = np.array([max(np.linalg.norm(H[v[d]] - H[v[d + 1]]), np.linalg.norm(H[v[d + 1]] - H[v[d + 2]]), np.linalg.norm(H[v[d + 2]] - H[v[d]])) for d in deb])
    print(nom, "triangles", len(P), "ecart normale max : >30 deg", int((mx > 30).sum()), ">50", int((mx > 50).sum()), " longues et minces", int((ar / e ** 2 < .02).sum()))
    q = np.nonzero(mx > 45)[0]; q = q[np.argsort(-ar[q])][:18]
    for j in q: print("   centre", c[j], "aire %.3f" % ar[j], "grand cote %.2f" % e[j], "ecarts", k[j].round(0))
    if len(a) > 2:
        p = np.array([float(x) for x in a[2].split(",")]); r = float(a[3]); w = np.linalg.norm(c - p, axis=1) < r; print("  pres de", p, ":", int(w.sum()), "triangles, ecarts moyens", mx[w].mean().round(1), "max", mx[w].max().round(1), "minces", int((ar[w] / e[w] ** 2 < .02).sum()))
