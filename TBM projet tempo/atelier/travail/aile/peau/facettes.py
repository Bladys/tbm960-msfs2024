"""ecart entre les facettes des grandes toles et la surface theorique : distance signee le long de la normale (positive : facette au-dessus de la peau)"""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); sys.path[:0] = A[1:3]
import cotes_aile as G
from cotes_aile import y_haut, y_bas
IN = .0254
o = bpy.data.objects.get("AILE_INTRADOS_G") or next(o for o in bpy.data.objects if o.name.startswith("AILE_INTRADOS")); u = set(v for p in o.data.polygons for v in p.vertices)
for v in o.data.vertices:
    if v.index not in u: w = o.matrix_world @ v.co / IN; print("sommet seul", o.name, round(w.x, 2), round(w.z, 2), round(-w.y, 2))
print([o.name for o in bpy.data.objects][:60])
for nom, face in (("AILE_EXTRADOS", "h"), ("AILE_INTRADOS", "b"), ("AILE_MARCHE", "h"), ("AILE_PLAQUES", "b"), ("AILE_BOUDIN_1", None)):
    o = next((o for o in bpy.data.objects if o.name.startswith(nom)), None)
    if o is None: print("absent", nom); continue
    me = o.data; me.calc_loop_triangles(); V = np.array([o.matrix_world @ v.co for v in me.vertices]) / IN; X = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
    if abs(X[:, 0]).max() > 0 and X[:, 0].mean() < 0: X[:, 0] *= -1
    T = np.array([t.vertices[:] for t in me.loop_triangles]); P = X[T]
    if face is None: continue
    B = np.array([[1/3, 1/3, 1/3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.7, .2, .1], [.1, .7, .2], [.2, .1, .7]]); Q = np.einsum("kj,ijl->ikl", B, P).reshape(-1, 3); f = y_haut if face == "h" else y_bas; y = f(Q[:, 0], Q[:, 2]); s = 1 if face == "h" else -1; e = .01; ny = 1 / np.sqrt(1 + ((f(Q[:, 0] + e, Q[:, 2]) - f(Q[:, 0] - e, Q[:, 2])) / (2 * e)) ** 2 + ((f(Q[:, 0], Q[:, 2] + e) - f(Q[:, 0], Q[:, 2] - e)) / (2 * e)) ** 2); d = s * (Q[:, 1] - y) * ny; k = np.abs(d) < .3 if nom != "AILE_MARCHE" else np.abs(d) < .6; k &= ny > .35
    # ne garder que les faces de peau (pas les chants)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); k &= np.repeat(s * n[:, 1] > .3, 7); q = d[k]; w = Q[k]
    print("%-15s ecart mini %.3f maxi %.3f  p1 %.3f p99 %.3f (in) ; maxi en x %.1f a %.1f ; mini en x %.1f a %.1f" % (nom, q.min(), q.max(), np.percentile(q, 1), np.percentile(q, 99), *w[int(np.argmax(q))][[0, 2]], *w[int(np.argmin(q))][[0, 2]]))
    for x0, x1 in ((29, 34), (34, 40), (40, 50), (50, 110), (110, 230), (230, 242)):
        g = (w[:, 0] >= x0) & (w[:, 0] < x1)
        if g.any(): print("     x %3d-%3d  %.3f .. %.3f" % (x0, x1, q[g].min(), q[g].max()))
