"""Detail d'un contact : tous les sommets de A dans B et de B dans A, donnes dans le repere H de repos de chacun et dans un repere local choisi.
blender ... --python contact.py -- <blend> A B sortie,compression,braquage [repere]    repere = T | liaisonG | liaisonD | tube"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; P = {}
def rep(o, z, x):
    z = np.array(z, float); z /= np.linalg.norm(z); x = np.array(x, float); x -= (x @ z) * z; x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(z, x); M[:3, 2] = z; M[:3, 3] = o; return M
def lit(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    m = c[t].mean(1); s = np.concatenate([c, m, (c[t[:, 0]] + c[t[:, 1]]) / 2, (c[t[:, 1]] + c[t[:, 2]]) / 2]); return dict(os=o.get("os", "FIXE"), co=c, s=s, arbre=BVHTree.FromPolygons(c.tolist(), t.tolist()))
for bloc in " ".join(A[1:]).split("/"):
    a, b, e, r = (bloc.split() + ["T"])[:4]; e = [None if x == "air" else float(x) for x in e.split(",")]; M = K.etat(e[0], e[1], e[2], 0); Q = {n: P.setdefault(n, lit(n)) for n in (a, b)}
    if r.startswith("liaison"): u, v = (np.array(K.bout_liaison(c), float) for c in ((1, -1) if r[-1] == "G" else (-1, 1))); R = rep(u, v - u, K.dt(0, 1, 0)); os_ = "BIELLE_LIAISON"
    elif r == "tube": u, v = np.array(K.RELAIS_A, float), np.array(K.PEDALES_LOIN, float); R = rep(u, v - u, (0, 1, 0)); os_ = "BIELLE_RESSORT"
    else: R = np.asarray(K.T2H, float); os_ = r if r in K.GROUPES else "JAMBE"
    I = np.linalg.inv(np.asarray(M[os_], float) @ R); print("==", a, "/", b, "etat", e, "repere", r, os_)
    for p, q in ((a, b), (b, a)):
        S = np.linalg.inv(np.asarray(M[Q[q]["os"]], float)) @ np.asarray(M[Q[p]["os"]], float); c = np.unique(np.round(Q[p]["s"], 4), axis=0); w = c @ S[:3, :3].T + S[:3, 3]; lo, hi = Q[q]["co"].min(0), Q[q]["co"].max(0); L = []
        for i in np.where(np.all((w > lo) & (w < hi), 1))[0]:
            h = Q[q]["arbre"].find_nearest(Vector(w[i])); d = (Vector(w[i]) - h[0]).dot(h[1])
            if d < -.004:
                n = 0; o_ = Vector(w[i]); di = Vector((.3713, .7319, .5714)).normalized()
                while n < 40:
                    k = Q[q]["arbre"].ray_cast(o_, di)
                    if k[0] is None: break
                    n += 1; o_ = k[0] + di * 1e-4
                if n % 2: x = I @ np.asarray(M[Q[p]["os"]], float) @ np.r_[c[i], 1]; L.append((-d, *x[:3]))
        L.sort(reverse=True); L = np.array(L) if L else np.zeros((0, 4)); print("  %s dans %s : %d points" % (p, q, len(L)), "profondeur max %.3f  boite" % L[:, 0].max() if len(L) else "", np.round(np.c_[L[:, 1:].min(0), L[:, 1:].max(0)], 2).tolist() if len(L) else "")
        for x in L[:14]: print("     %.3f  (%.3f, %.3f, %.3f)" % tuple(x))
