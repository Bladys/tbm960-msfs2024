# -*- coding: utf-8 -*-
"""Croisements exacts de surfaces entre le module corps et tous les autres, les deux groupes places chacun par K.etat : croise2.py -- <blend> [etats=tout|sol|retrait|braq] [min=1]
(l'outil du module soute suppose les pieces du module fixes : il ne vaut pas pour des pieces du groupe JAMBE pendant la rentree)."""
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
from mathutils.bvhtree import BVHTree
import cotes_train as K
a = sys.argv[sys.argv.index("--") + 1:]; Q = dict(x.split("=", 1) for x in a[1:] if "=" in x); MOD = Q.get("module", "corps"); bpy.ops.wm.open_mainfile(filepath=a[0]); IN = .0254; P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_"): continue
    me = o.data; B = np.array(o.matrix_world); c = np.array([v.co for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.array([tuple(x.vertices) for x in me.loop_triangles])
    if len(t): P.append(dict(nom=o.name, os=o.get("os", "FIXE") if o.get("os") in K.GROUPES else "FIXE", mod=o.get("module", ""), co=c, tri=t))
def arbre(c, t): return BVHTree.FromPolygons(c.tolist(), t.tolist())
M_ = [p for p in P if p["mod"] == MOD]; X = [p for p in P if p["mod"] != MOD]; print("miens", len(M_), sorted({p["os"] for p in M_}), "autres", len(X))
for p in M_: p["b"] = arbre(p["co"], p["tri"]); p["lo"], p["hi"] = p["co"].min(0), p["co"].max(0)
RET = [("sortie %.2f" % k, (k, None, 0, 0)) for k in (1, .9, .75, .6, .5, .4, .3, .22, .15, .11, .08, .06, .04, .02, 0)]
SOL = [("detendu", (1, -K.DETENTE, 0, 0)), ("statique", (1, 0, 0, 0)), ("comprime", (1, K.ECRASEMENT, 0, 0))] + [("braquage %+d" % b, (1, 0, b, 0)) for b in (28, -28)] + [("comprime %+d" % b, (1, K.ECRASEMENT, b, 0)) for b in (28, -28)]
BRQ = [("braq %+d" % b, (1, 0, b, 0)) for b in range(-28, 29, 2)] + [("comp %+d" % b, (1, K.ECRASEMENT, b, 0)) for b in range(-28, 29, 7)] + [("det %+d" % b, (1, -K.DETENTE, b, 0)) for b in range(-28, 29, 7)]
E = dict(retrait=RET, sol=SOL, tout=RET + SOL, braq=BRQ)[Q.get("etats", "tout")]; vus = {}; deja = {}
for k, (nom, et) in enumerate(E):
    G = K.etat(*et); mat = lambda g: np.array(G[g]) if g != "FIXE" and g in G else np.eye(4)
    for q in X:
        for g in {p["os"] for p in M_}:
            R = np.linalg.inv(mat(g)) @ mat(q["os"]); cle = (q["nom"], g); vu = deja.setdefault(cle, [])
            if any(np.abs(R - r).max() < 1e-6 for r in vu): continue
            vu.append(R); c = q["co"] @ R[:3, :3].T + R[:3, 3]; lo, hi = c.min(0), c.max(0); b = None
            for p in M_:
                if p["os"] != g or np.any(lo > p["hi"]) or np.any(hi < p["lo"]): continue
                if b is None: b = arbre(c, q["tri"])
                L = p["b"].overlap(b)
                if L: z = np.array([p["co"][p["tri"][i]].mean(0) for i, _ in L]); vus.setdefault((p["nom"], q["nom"]), []).append((len(L), nom, z.min(0), z.max(0)))
for (a_, b_), L in sorted(vus.items()):
    w = max(L, key=lambda x: x[0]); print("CROISE %-24s %-24s %4d paires a %-13s x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f  %d etat(s) : %s" % (a_, b_, w[0], w[1], w[2][0], w[3][0], w[2][1], w[3][1], w[2][2], w[3][2], len(L), ", ".join(x[1] for x in L[:5])))
print("TOTAL", len(vus))
