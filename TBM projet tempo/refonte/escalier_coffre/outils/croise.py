# -*- coding: utf-8 -*-
"""Surfaces qui se coupent entre groupes mobiles differents, a tous les pas d'un mecanisme. Marche aussi sur les coques ouvertes (collisions_fus.py compte les traversees d'un rayon, ce qui trompe sur une coque sans dos).
blender --background --python croise.py -- <fichier.blend> <sortie.json> [modules=escalier,coffre] [noms=ISSUE_] [etats=cabine+pilote+soute+gpu+issue]"""
import sys, os, json
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, [a[3:] for a in A if a.startswith("sf=")][0])
import bpy, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[2:] if "=" in a); IN = .0254; MODS = Q.get("modules", "escalier,coffre").split(","); NOMS = tuple(Q["noms"].split(",")) if "noms" in Q else None; P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o.get("atlas") in ("U", "E", "I", "J") or not len(o.data.polygons): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    P.append(dict(nom=o.name, os=o["os"] if o["os"] in K.GROUPES else "FUSELAGE", mod=o.get("module", ""), co=c, tri=t, moi=(o.name.startswith(NOMS) if NOMS else o.get("module") in MODS)))
print(len(P), "pieces,", sum(p["moi"] for p in P), "a moi"); R = {}
for n in Q.get("etats", "cabine+pilote+soute+gpu").split("+"):
    for t in (0, .04, .1, .15, .2, .3, .4, .5, .6, .7, .8, .9, 1):
        M = K.etat(**{n: t})
        for p in P:
            m = M[p["os"]]; p["c"] = p["co"] @ m[:3, :3].T + m[:3, 3]; p["lo"], p["hi"] = p["c"].min(0), p["c"].max(0); p["b"] = None
        bouge = {g for g in M if np.abs(M[g] - np.eye(4)).max() > 1e-9} if t else None
        for i, p in enumerate(P):
            for q in P[i + 1:]:
                if p["os"] == q["os"] or not (p["moi"] or q["moi"]): continue
                if bouge is not None and p["os"] not in bouge and q["os"] not in bouge: continue
                if np.any(p["lo"] > q["hi"]) or np.any(q["lo"] > p["hi"]): continue
                for w in (p, q):
                    if w["b"] is None: w["b"] = BVHTree.FromPolygons(w["c"].tolist(), w["tri"].tolist())
                k = p["b"].overlap(q["b"])
                if k:
                    x = np.array([p["c"][p["tri"][a]].mean(0) for a, _ in k]); e = R.setdefault("|".join(sorted((p["nom"], q["nom"]))), {}); e["%s %.2f" % (n, t)] = [len(k), [round(float(v), 2) for v in x.mean(0)]]
json.dump(R, open(A[1], "w"), indent=0); print("couples qui se coupent :", len(R))
