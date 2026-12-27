import bpy, sys, numpy as np; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import cotes_aile as G
np.set_printoptions(suppress=True, precision=2, linewidth=170)
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
for o in bpy.data.objects:
    if "RADAR" not in o.name or o.type != "MESH": continue
    M = np.array(o.matrix_world); V = np.array([v.co for v in o.data.vertices]); V = (M[:3, :3] @ V.T).T + M[:3, 3]; V = V / .0254; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
    s = "" if V[:, 0].mean() > 0 else " (droite)"
    am = G.a_ba(np.abs(V[:, 0])); d = np.full(len(V), 9.0)
    k = V[:, 2] < am; d[k] = np.where(V[k, 1] > 0.5 * (G.y_haut(np.abs(V[k, 0]), V[k, 2]) + G.y_bas(np.abs(V[k, 0]), V[k, 2])), V[k, 1] - G.y_haut(np.abs(V[k, 0]), V[k, 2]), G.y_bas(np.abs(V[k, 0]), V[k, 2]) - V[k, 1])
    print(o.name + s, "x %.2f %.2f  y %.2f %.2f  a %.2f %.2f" % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))
    if "CORPS" in o.name or "COLL" in o.name:
        for a in (-132.2, -133, -134, -136, -138, -140, -142):
            for f, nom in ((G.y_haut, "haut"), (G.y_bas, "bas")):
                q = (np.abs(V[:, 2] - a) < .6) & (np.abs(d) < .3); q &= (V[:, 1] > -2.7) if nom == "haut" else (V[:, 1] <= -2.7)
                if q.any(): print("   a %.1f %s : pied x %.2f a %.2f, d max %.2f" % (a, nom, V[q, 0].min(), V[q, 0].max(), d[q].max()))
