# profondeur (mm) des croisements entre deux pieces fermees, par etat : points echantillonnes sur A situes du cote interieur de la face la plus proche de B
import sys, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, famille as FA, bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
np.set_printoptions(precision=2, suppress=True)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; X = [a for a in A[1:] if "=" not in a]; Q = dict(a.split("=", 1) for a in A[1:] if "=" in a)
def geo(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return c, t.reshape(-1, 3), (o["os"] if o["os"] in K.GROUPES else FA.RACINE)
b_ = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)], float) / 6
ET = eval(Q["etats"]) if "etats" in Q else [{}] + [{"aileron": v} for v in (-20, -14, -7, 5, 10, 15)] + [{"tab": v} for v in (-14, -7, 7, 14)]
for paire in X:
    na, nb = paire.split("/"); GA, GB = geo(na), geo(nb); s = []
    for et in ET:
        M = K.etat(**et); ca, cb = [g[0] @ M[g[2]][:3, :3].T + M[g[2]][:3, 3] for g in (GA, GB)]; pire = (0, None)
        for (c1, t1), (c2, t2) in (((ca, GA[1]), (cb, GB[1])), ((cb, GB[1]), (ca, GA[1]))):
            T1, T2 = BVHTree.FromPolygons(c1.tolist(), t1.tolist()), BVHTree.FromPolygons(c2.tolist(), t2.tolist()); r = T1.overlap(T2)
            for i in {a for a, _ in r}:
                for p in b_ @ c1[t1[i]]:
                    q, n, _, d = T2.find_nearest(tuple(p))
                    if (p - np.array(q)) @ np.array(n) < 0 and d > pire[0] and d < .5: pire = (d, p)
        s.append("%s:%s" % (",".join("%s %g" % k for k in et.items()) or "repos", "0" if pire[1] is None else "%.1f mm en %s" % (pire[0] * 25.4, pire[1].round(2).tolist())))
    print("FOND", na, "/", nb, "|", " ; ".join(s))
sys.stdout.flush(); os._exit(0)
