# -*- coding: utf-8 -*-
"""Passages entre groupes mobiles : penetration des maillages dans plusieurs etats du train.
blender --background --python collisions_train.py -- <fichier.blend> [module=<nom>] [capot=1] [min=.04] [etats=retrait|sol|tout]
capot=1 : ajoute les pieces sans articulation connue. fixes=1 : compare aussi deux pieces du meme groupe quand elles viennent de deux modules differents (attaches contre capot et moteur, par exemple).
Une ligne par couple de pieces de groupes differents dont une surface entre de plus de min pouces dans l'autre."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; MIN = float(Q.get("min", .04)); MOD = Q.get("module")
P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or ("os" not in o and not Q.get("capot")): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t): P.append(dict(ouvert=o.get('ouvert'), nom=o.name, os=o.get("os", "FIXE") if o.get("os") in K.GROUPES else "FIXE", mod=o.get("module", ""), co=c, tri=t, arbre=BVHTree.FromPolygons(c.tolist(), t.tolist()), ech=c[:: max(1, len(c) // 1500)], lo=c.min(0), hi=c.max(0)))
for q in [x for x in P if x["nom"].endswith("_INT")]:
    p = next((x for x in P if x["nom"] == q["nom"][:-4]), None)
    if p: c = np.vstack([p["co"], q["co"]]); t = np.vstack([p["tri"], q["tri"] + len(p["co"])]); p.update(co=c, tri=t, arbre=BVHTree.FromPolygons(c.tolist(), t.tolist()), ech=c[:: max(1, len(c) // 3000)], lo=c.min(0), hi=c.max(0)); P = [x for x in P if x is not q]
RETRAIT = [("sortie %.2f" % k, (k, None, 0, 0)) for k in (1, .9, .75, .6, .5, .4, .3, .22, .15, .11, .08, .06, .04, .02, 0)]; SOL = [("detendu", (1, -K.DETENTE, 0, 0)), ("statique", (1, 0, 0, 0)), ("comprime", (1, K.ECRASEMENT, 0, 0)), ("braquage +28", (1, 0, 28, 0)), ("braquage -28", (1, 0, -28, 0)), ("comprime +28", (1, K.ECRASEMENT, 28, 0)), ("comprime -28", (1, K.ECRASEMENT, -28, 0))]
E = dict(retrait=RETRAIT, sol=SOL, tout=RETRAIT + SOL)[Q.get("etats", "tout")]; vus = {}
for nom, et in E:
    M = K.etat(*et); G = {g: np.linalg.inv(m) for g, m in M.items()}
    for i, p in enumerate(P):
        for q in P[i + 1:]:
            if (p["os"] == q["os"] and not (Q.get("fixes") and p["mod"] != q["mod"] and nom == E[0][0])) or (MOD and MOD not in (p["mod"], q["mod"])): continue
            pire = 0.0; ou = None
            for a, b in ((p, q), (q, p)):                                       # sommets de a dans le repere de b
                R = G[b["os"]] @ M[a["os"]]; c = a["ech"] @ R[:3, :3].T + R[:3, 3]; m = np.all((c > b["lo"] - .01) & (c < b["hi"] + .01), 1)
                if not m.any(): continue
                for v in c[m]:
                    r = b["arbre"].find_nearest(Vector(v))
                    if r[0] is None: continue
                    d = (Vector(v) - r[0]).dot(r[1])
                    if d < -MIN and -d > pire:                                  # verifie que le point est vraiment dedans : parite d'un rayon
                        n = 0; o_ = Vector(v); di = Vector((.3713, .7319, .5714)).normalized()
                        while n < 40:
                            h = b["arbre"].ray_cast(o_, di)
                            if h[0] is None: break
                            n += 1; o_ = h[0] + di * 1e-4
                        if n % 2 and not (a.get('ouvert') or b.get('ouvert')): pire = -d; W = M[b["os"]]; ou = (W @ np.r_[v, 1.0])[:3]
            if pire > MIN:
                k = tuple(sorted((p["nom"], q["nom"]))); vus.setdefault(k, []).append((pire, nom, ou))
for (a, b), L in sorted(vus.items(), key=lambda kv: -max(x[0] for x in kv[1])):
    w = max(L, key=lambda x: x[0]); print("CONTACT %-28s %-28s %.2f in  a %-13s en (%.1f, %.1f, %.1f)  dans %d etat(s) : %s" % (a, b, w[0], w[1], *w[2], len(L), ", ".join(x[1] for x in L[:6])))
print("RESULTAT :", "aucun contact" if not vus else "%d couple(s) en contact" % len(vus))
