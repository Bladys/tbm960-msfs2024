import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_mecavolet as M
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def pts(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; p = np.arange(len(c))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in me.edges: p[f(e.vertices[0])] = f(e.vertices[1])
    return c, np.array([f(i) for i in range(len(c))])
I = np.linalg.inv(M.MV["E"]); loc = lambda c: (c @ I[:3, :3].T + I[:3, 3]) * 25.4
print("VOIS objets", [o.name for o in bpy.data.objects if "BORD" in o.name or "NERVURE" in o.name or "PAROI" in o.name])
for n in [x for x in ("COMMANDE_POULIES", "AILE_NERVURE_E") if x in bpy.data.objects]:
    c, g = pts(n); q = loc(c)
    for u in np.unique(g):
        z = q[g == u]
        if z[:, 2].max() > -40 and z[:, 2].min() < 130: print("VOIS", n, "verin E x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % tuple(np.stack([z.min(0), z.max(0)], 1).ravel()), len(z))
c, g = pts("COMMANDE_CABLES"); q = loc(c)
for u in np.unique(g):
    z = q[g == u]; b = np.arange(-40, 131, 17); z = z[np.argsort(z[:, 2])]
    e = bpy.data.objects["COMMANDE_CABLES"].data.edges
print("VOIS cables, aretes qui traversent z = -20, 40, 77, 100 (repere du verin E) :")
E_ = np.array([v.vertices[:] for v in bpy.data.objects["COMMANDE_CABLES"].data.edges])
for z0 in (-20, 40, 77, 100):
    a, b = q[E_[:, 0]], q[E_[:, 1]]; m = (a[:, 2] - z0) * (b[:, 2] - z0) < 0; w = (z0 - a[m, 2]) / (b[m, 2] - a[m, 2]); X = a[m] + (b[m] - a[m]) * w[:, None]; X = X[np.abs(X[:, 0]) < 150]
    if len(X):
        done = np.zeros(len(X), bool)
        for i in range(len(X)):
            if done[i]: continue
            k = np.linalg.norm(X - X[i], axis=1) < 5; done |= k; print("VOIS   z %d : x %.1f y %.1f" % (z0, *X[k].mean(0)[:2]))
c, _ = pts("COMMANDE_CABLES")
for j in range(4):
    J = np.linalg.inv(M._axe(j)); q = (c @ J[:3, :3].T + J[:3, 3]) * 25.4; a, b = q[E_[:, 0]], q[E_[:, 1]]; m = (a[:, 2] - 17.3) * (b[:, 2] - 17.3) < 0
    if m.any(): w = (17.3 - a[m, 2]) / (b[m, 2] - a[m, 2]); X = a[m] + (b[m] - a[m]) * w[:, None]; print("VOIS ferrure", j, np.round(np.unique(np.round(X[:, :2] / 4), axis=0) * 4, 0).tolist())
for t in (-56, -70, -90, -115, -200, -400):      # hauteur de l'axe de la bielle 4 au-dessus de la peau et de la doublure
    a, b = map(np.array, G.BIELLES[4]); u = (np.array([G.RAIL_E.sht(p)[2] for p in (a, b)])); w = (t - u[0]) / (u[1] - u[0]); P = a + (b - a) * w; s, h, _ = G.RAIL_E.sht(P); print("VOIS bielle 4 t %d s %.1f h %.1f, au-dessus de la peau %.1f mm" % (t, s, h, h - float(M.h_peau("E", s, float(t)))))
import inspect, fonte; print("VOIS", inspect.signature(fonte.cylindre), inspect.signature(fonte.moins), inspect.signature(fonte.coule)); print("VOIS", (fonte.cylindre.__doc__ or "")[:200])
