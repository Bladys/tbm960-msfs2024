# -*- coding: utf-8 -*-
"""Vrais croisements de triangles entre groupes mobiles, dans tous les etats de la porte de cabine. bl croise.py <fus1.blend> [module=porte_cabine]
Le controle collisions_fus.py juge « dedans » par la parite d'un rayon : faux des qu'une des deux pieces est un ruban ouvert ou une decalcomanie. Ici, seuls comptent les triangles qui se coupent (BVHTree.overlap), et la profondeur est la plus petite translation, parmi 26 directions, qui defait le croisement."""
import sys, os
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(ICI, "..", "..", "avion", "src", "fuselage")))
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); MOD = Q.get("module", "porte_cabine"); IN = .0254; P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t): P.append(dict(nom=o.name, os=o["os"] if o["os"] in K.GROUPES else "FUSELAGE", mod=o.get("module", ""), co=c, tri=t))
D = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)], float); D /= np.linalg.norm(D, axis=1)[:, None]; vus = {}
def coupe(a, b, ta, tb): return BVHTree.FromPolygons(a.tolist(), ta.tolist()).overlap(BVHTree.FromPolygons(b.tolist(), tb.tolist()))
for t in (0, .04, .1, .15, .2, .3, .4, .5, .6, .7, .8, .9, 1):
    M = K.etat(cabine=t); W = [p["co"] @ M[p["os"]][:3, :3].T + M[p["os"]][:3, 3] for p in P]; lo, hi = np.array([w.min(0) for w in W]), np.array([w.max(0) for w in W]); arb = {}
    for i, p in enumerate(P):
        for j in range(i + 1, len(P)):
            q = P[j]
            if p["os"] == q["os"] or MOD not in (p["mod"], q["mod"]) or (lo[i] > hi[j]).any() or (lo[j] > hi[i]).any(): continue
            for k in (i, j):
                if k not in arb: arb[k] = BVHTree.FromPolygons(W[k].tolist(), P[k]["tri"].tolist())
            r = arb[i].overlap(arb[j])
            if not r: continue
            r = np.array(r); ta, tb = p["tri"][np.unique(r[:, 0])], q["tri"][np.unique(r[:, 1])]; c = W[i][ta].mean((0, 1)); prof = 9.9
            for e in (.005, .01, .02, .04, .08, .16, .32):
                if any(not coupe(W[i] + e * d, W[j], ta, tb) for d in D): prof = e; break
            vus.setdefault((p["nom"], q["nom"]), []).append((prof, t, len(r), c))
for (a, b), L in sorted(vus.items(), key=lambda kv: -max(x[0] for x in kv[1])): w = max(L, key=lambda x: x[0]); print("CROISE %-24s %-24s <= %.3f in  a %.2f  %4d paires en (%.1f, %.1f, %.1f)  etats : %s" % (a, b, w[0], w[1], w[2], *w[3], " ".join("%g" % x[1] for x in L)))
print("CROISEMENTS :", len(vus))
