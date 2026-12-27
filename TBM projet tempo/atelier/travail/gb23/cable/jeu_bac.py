"""Jeu entre l'axe des cables (24 points par anneau, rayon vrai) et les toles du grand bac et du bac gauche : le plus petit, par brin. Positif = jeu ; negatif = enfonce. jeu_bac.py -- voisins_m.blend"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouv_gb23_cable as C, cotes_gb23 as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o = bpy.data.objects[n]; me = o.data; me.calc_loop_triangles(); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return c[:, [0, 2, 1]] * [1, 1, -1] * 1000, np.array([t.vertices[:] for t in me.loop_triangles])
for bac, brins, r in (("CAR_BAC", ("rouleau_a", "rouleau_u", "rouleau_x", "arche_1", "arche_2"), G.D_CABLE / 2 * 25.4), ("CAR_BAC_G", ("alternatif",), 10.0)):
    Q, U = lit(bac); b = BVHTree.FromPolygons(Q.tolist(), U.tolist())
    for k in brins:
        P = (C.ROULEAU[k] if k != "alternatif" else C.ALTERNATIF) * 25.4; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; d = np.array([b.find_nearest(p.tolist())[3] for p in P]) - r; pt = [b.find_nearest(p.tolist()) for p in P]
        loin = np.ones(len(P), bool)
        if k == "rouleau_a": loin = P[:, 2] < -300                                  # la traversee voulue de la paroi avant
        i = np.nonzero(loin)[0][np.argmin(d[loin])]; n = d[loin] < 0; print("JEU %-10s contre %-9s mini %6.1f mm a (%d, %d, %d), point %d ; tole la plus proche (%d, %d, %d) normale %s ; points enfonces %d sur %d" % (k, bac, d[i], *P[i].round(), i, *np.round(pt[i][0]), np.round(np.array(pt[i][1]), 2).tolist(), n.sum(), loin.sum()))
    print("     tole", bac, "x", Q[:, 0].min().round(1), Q[:, 0].max().round(1), "h", Q[:, 1].min().round(1), Q[:, 1].max().round(1), "a", Q[:, 2].min().round(1), Q[:, 2].max().round(1))
