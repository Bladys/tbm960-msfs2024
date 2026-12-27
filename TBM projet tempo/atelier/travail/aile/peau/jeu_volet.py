import sys, os; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G, pieces_aile_peau as P
from mathutils.bvhtree import BVHTree; from mathutils import Vector
np.set_printoptions(suppress=True, precision=2, linewidth=180)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
o = bpy.data.objects["VOLET_CORPS"]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; V = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
me.calc_loop_triangles(); T = [tuple(t.vertices) for t in me.loop_triangles]
g = np.array([.05, .1, .15, .2, .3, .4, .45, .5, .55, .6, .64, .7, .77, .8, .86, .9]); D = {}
print("g        ", g)
for x in (34.6, 35.2, 36, 37, 38, 40, 42, 45, 60, 100, 150, 190):
    a = float(G.LEVRE(x)) + g * float(G.LEVRE_B(x) - G.LEVRE(x)); yh = G.y_haut(np.full(len(a), x), a); m = np.full(len(a), 9.0); r = np.full(len(a), 9.0)
    for e in (0, .02, .05, .1, .15, .2, .25, .294):
        if e not in D: M = K.etat(volet=e)[o["os"]]; D[e] = BVHTree.FromPolygons((V @ M[:3, :3].T + M[:3, 3]).tolist(), T)
        for i in range(len(a)):
            h = D[e].ray_cast(Vector((x, yh[i] + .5, a[i])), Vector((0, -1, 0)))
            if h[0] is not None:
                d = yh[i] - h[0].y; m[i] = min(m[i], d)
                if e == 0: r[i] = d
    print("x %.1f volet reel (min des etats)" % x, m); print("        au repos              ", r); print("        courbe commune        ", P.d_volet(x, g)); print("        panneau A=1           ", P.profondeur(x, g, 1.0)); print("        panneau A=0           ", P.profondeur(x, g, 0.0))
