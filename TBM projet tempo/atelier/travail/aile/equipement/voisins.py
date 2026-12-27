# pièces dont un sommet ou une face tombe près d'un point (x, a) sous l'intrados : voisins.py <blend> x,a,rayon ...
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for t in A[1:]:
    x, a, r = map(float, t.split(",")); print("== autour de x %.1f a %.1f rayon %.1f" % (x, a, r))
    for o in bpy.context.scene.objects:
        if o.type != "MESH": continue
        me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); V = (V @ M[:3, :3].T + M[:3, 3]) / .0254; H = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
        P = np.concatenate([H[T].mean(1), H[T].mean(1) * .4 + H[T[:, 0]] * .6, H[T].mean(1) * .4 + H[T[:, 1]] * .6, H[T].mean(1) * .4 + H[T[:, 2]] * .6]) if len(T) else H; m = np.hypot(P[:, 0] - x, P[:, 2] - a) < r
        if m.any(): print("VOISIN %-34s %-14s cote %-2s y %.2f a %.2f" % (o.name, o.get("module", "?"), o.get("cote", ""), P[m, 1].min(), P[m, 1].max()))
