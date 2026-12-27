# flottement des tirets selon les anneaux imposes (sans reconstruire le module)
import sys, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import pieces_gpu_cable as P, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ec = lambda s: P.ecart(s, P.L_TOT)
def flotte(p, q, etats):
    out = 0; ou = None
    for et in etats:
        f = (lambda c: c) if et is None else (lambda c: K.deforme("CABLE", et, np.asarray(c, float))); v, w = f(p.v), f(q.v); b = BVHTree.FromPolygons(np.asarray(v).tolist(), [list(x) for x in p.f]); g = np.array([(Vector(x) - r[0]).dot(r[1]) for x, r in ((x, b.find_nearest(Vector(x))) for x in np.asarray(w).tolist())]); k = int(np.argmax(g))
        if g[k] > out: out, ou = g[k], (et, np.round(w[k], 1).tolist())
    return out, ou
tri = lambda p: sum(len(x) - 2 for x in p.f)
ab = [P.abscisses(2.3, P.S_J - .8, P.FRETTES, z) for z in (0, .5)]
for F in ():
    S = P.anneaux(P.SOL, -1.6, P.S_J, 9.3, 7.0, forces=F); p, q = P.cable(P.SOL, S, ab, ec, P.L_TOT); print("ESSAI fixe", F, "anneaux", len(S), "triangles", tri(p), "flottement max %.3f %s" % flotte(p, q, (None,)))
ab = [P.abscisses(2.3, P.L_TOT - P.D_CONE - 2.2, P.FRETTES, z) for z in (0, .5)]; ab = [q[q > P.S_J + .6] for q in ab]
for sans in ((3, 8), (3, 17), (8, 17), (3,), (8,)):
    S = P.anneaux(P.SOL, P.S_J, P.L_TOT + 1.0, 17.5, 5.0, etats=(.3, .55, .8, 1.0), forces=[s + k * P.L_TIRET / 2 for i, s in enumerate(ab[0]) if i not in sans for k in (-1, 1)] + P.FRETTES[7:9] + P.CONE(P.L_TOT)); p, q = P.cable(P.SOL, S, ab, ec, P.L_TOT, etats=(.2, .3, .4, .5, .6, .7, .8, 1.0)); print("ESSAI souple sans", sans, "anneaux", len(S), "triangles", tri(p), "flottement max %.3f %s" % flotte(p, q, (.001, .3, .55, .8, 1)))
