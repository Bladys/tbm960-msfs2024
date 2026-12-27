"""jeu.py -- fichier.blend limite sauf r "x,y,a;x,y,a;..." [r "..."] : distance (pouces) du bord d'un tube FIXE de rayon r sur la courbe souple passant par ces points a chaque objet, dans tous les etats ; sauf = debuts de noms ignores, separes par des virgules"""
import sys
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src"; sys.path.insert(0, S)
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
from formes import souple
bpy.ops.wm.open_mainfile(filepath=A[0]); LIM = float(A[1]); SAUF = tuple(q for q in A[2].split(",") if q); C = []
for r, t in zip(A[3::2], A[4::2]): C.append((float(r), np.array(souple([tuple(float(v) for v in q.split(",")) for q in t.split(";")], .3))))
P = []
lo = np.min([c.min(0) for _, c in C], 0) - 14; hi = np.max([c.max(0) for _, c in C], 0) + 14
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or o.name.startswith(SAUF or ("\0",)): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t): P.append((o.name, o.get("os") if o.get("os") in K.GROUPES else "FIXE", BVHTree.FromPolygons(c.tolist(), t.tolist())))
E = [("s%.2f" % k, (k, None, 0, 0)) for k in (1, .9, .75, .6, .5, .4, .3, .22, .15, .11, .08, .06, .04, .02, 0)] + [("detendu", (1, -K.DETENTE, 0, 0)), ("comprime", (1, K.ECRASEMENT, 0, 0)), ("+28", (1, 0, 28, 0)), ("-28", (1, 0, -28, 0)), ("+14", (1, 0, 14, 0)), ("-14", (1, 0, -14, 0))]; M = {n: {g: np.linalg.inv(m) for g, m in K.etat(*e).items()} for n, e in E}
for k, (r, c) in enumerate(C):
    R = []
    for nom, os_, T in P:
        best = (9e9,)
        for n, _ in (E if os_ != "FIXE" else E[:1]):
            G = M[n][os_] if os_ in M[n] else np.eye(4); q = c @ G[:3, :3].T + G[:3, 3]
            for i, v in enumerate(q):
                h = T.find_nearest(Vector(v), LIM + r)
                if h[0] is not None and h[3] - r < best[0]: best = (h[3] - r, n, c[i].round(2).tolist())
        if best[0] < LIM: R.append((round(best[0], 2), nom, os_) + best[1:])
    print("TUBE", k, "longueur %.1f" % float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum()))
    for q in sorted(R): print("  JEU", *q)
