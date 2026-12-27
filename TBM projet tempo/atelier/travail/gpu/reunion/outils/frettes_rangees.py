# frettes du cable range : recouvrement par le brin tenu, ou par les boucles voisines
import sys, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import pieces_gpu_cable as P
from mathutils import Vector
from mathutils.bvhtree import BVHTree
L = P.L_RANGE; ec = lambda s: P.ecart(s, L); S = P.anneaux(P.RANGE, -1.6, L + 1.0, 14.0, 5.0, forces=P.CONTACTS + P.CONE(L)); FF = P.cale(P.FRETTES_RANGE[:-1], S); print("RANGEE contacts", np.round(P.CONTACTS, 1), "frettes", np.round(P.FRETTES_RANGE, 1), "->", np.round(FF, 1))
B = [P.brin(P.RANGE, S, s, ec, lambda u: P.rayon(u, L)) for s in (1, -1)]; w = np.array([(a, d, 1 - a - d) for a in np.linspace(0, 1, 6) for d in np.linspace(0, 1, 6) if a + d <= 1.0001])
for s in FF:
    f = P.frette(P.RANGE, s, ec, S=S); v = np.asarray(f.v); T = [t for q in f.f if len(q) == 4 for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]; x = np.einsum("kj,njc->nkc", w, v[np.array(T)]).reshape(-1, 3); i = int(np.searchsorted(S, s) - 1); out = []
    for mot, garde in (("tenu", lambda k: abs(k - i) <= 1), ("voisin", lambda k: abs(k - i) > 1)):
        V, F, o = [], [], 0
        for p, vv, cr in B:
            F += [[o + z for z in q] for q in p.f if len(q) == 3 and garde(min(q) // 6)]; V += np.asarray(p.v).tolist(); o += len(p.v)
        b = BVHTree.FromPolygons(V, F); m = np.array([max(0.0, (z[0] - Vector(y)).dot(z[1])) if z[0] is not None else 0 for y in x.tolist() for z in (b.find_nearest(Vector(y)),)]); d = np.array([b.find_nearest(Vector(y))[3] for y in x.tolist()]); m = np.where(d < 1.0, m, 0); out.append("%s %.3f in %2.0f %%" % (mot, m.max(), 100 * (m > .002).mean()))
    print("RANGEE  s %.1f  troncon %.2f in  pliure %.1f deg : " % (s, S[i + 1] - S[i], np.degrees(np.arccos(np.clip(np.dot(*P.RANGE.rep(S[i:i + 2])[1]), -1, 1)))), " | ".join(out), np.round(v.mean(0), 1))
