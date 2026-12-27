# sommets d'une pièce qui sortent de l'intrados : perce.py <blend> <nom>
import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"); import chemin, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n in A[1:]:
    o = bpy.data.objects[n]; me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); V = (V @ M[:3, :3].T + M[:3, 3]) / .0254; H = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
    yb = np.asarray(G.y_bas(H[:, 0], H[:, 2])).ravel(); d = yb - H[:, 1]; k = (d > .02) & (H[:, 0] > 20) & (H[:, 0] < 235); print("PERCE", n, "module", o.get("module"), "sommets dehors", int(k.sum()), "sur", len(H))
    if k.any():
        Q = H[k]; e = d[k]; g = np.round(Q[:, 0] / 4)
        for q in np.unique(g): m = g == q; print("PERCE   x %.1f..%.1f  a %.1f..%.1f  y %.2f..%.2f  dépasse de %.2f in au plus" % (Q[m, 0].min(), Q[m, 0].max(), Q[m, 2].min(), Q[m, 2].max(), Q[m, 1].min(), Q[m, 1].max(), e[m].max()))
