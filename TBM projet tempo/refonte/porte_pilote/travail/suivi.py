# ou la reduction abime-t-elle la garniture haute ? on mesure l'ecart apres chaque etape
import sys, os
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1:][0]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import fonte as C, pieces_fus_porte_pilote as M
P0 = np.array([24.87, 9.52, -144.47]); M.trous_(); P, _ = C.maille(M.f_haut, (22.9, 8.0, -146.2), (25.9, 12.0, -142.6), .1); P = P[~M.cache_haut(P) & (np.abs(M.f_haut(P)) < .012) & (P > [23.1, 8.2, -146.0]).all(1) & (P < [25.7, 11.8, -142.8]).all(1)]; print(len(P), "temoins")
def mesure(quand, V, F_):
    t = BVHTree.FromPolygons(np.asarray(V).tolist(), np.asarray(F_).tolist()); d = np.array([t.find_nearest(Vector(p))[3] for p in P]); i = d.argmax(); print("%-14s %6d tri : ecart max %.3f en %s ; %d au-dela de .04" % (quand, len(F_), d.max(), np.round(P[i], 2), (d > .04).sum()), flush=True)
rep, cal, bas = M.repare, M.cale, M.bascule
def lit(me): V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); return V.reshape(-1, 3), F_.reshape(-1, 3)
def repare(me): mesure("reduit", *lit(me)); rep(me); mesure("repare", *lit(me))
def cale(f, V, F_, L, t): r = cal(f, V, F_, L, t); mesure("cale", r[0], F_); return r
def bascule(f, V, F_):
    F2 = F_
    for k in range(10):
        g, n = bas(f, V, F2, 1)
        T0, T1 = {tuple(sorted(t)) for t in F2.tolist()}, {tuple(sorted(t)) for t in g.tolist()}; pr = lambda t: np.linalg.norm(V[list(t)].mean(0) - P0) < 1.3
        mesure("bascule %d (%d)" % (k, n), V, g)
        for t in [t for t in T0 - T1 if pr(t)]: print("        ote", np.round(V[list(t)], 2).tolist())
        for t in [t for t in T1 - T0 if pr(t)]: print("        mis", np.round(V[list(t)], 2).tolist())
        F2 = g
        if not n: break
    return F2, 0
M.repare, M.cale, M.bascule = repare, cale, bascule; M.deplie_ = lambda o: 0; M.garnitures(("haut",))
