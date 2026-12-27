# -*- coding: utf-8 -*-
"""bl vu_du_dehors.py <fuselage fini.blend> <sortie.json> pieces=KARMAN_,PEAU_ [rayons=96] : quelles faces de ces pieces voit-on quand l'avion est entier (ailes, trains, moteur poses), portes fermees puis ouvertes ? Un rayon au hasard, du cote de la face, sort de l'avion, ou rencontre la cabine ouverte."""
import sys, os, json, math, time
A0 = sys.argv[sys.argv.index("--") + 1:]; FB, OUT = A0[:2]; OP = dict(a.split("=", 1) for a in A0[2:]); R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = os.path.join(R, "avion", "projet"); FUS = os.path.join(J, "TBM960_FUSELAGE.blend"); memes = os.path.normcase(os.path.abspath(FB)) == os.path.normcase(os.path.abspath(FUS))
sys.argv = ["regarde.py", "--", FB, os.path.join(os.path.dirname(OUT), "_.png"), "passes=1"] + ([] if memes else ["contexte=" + FUS, "remplace=" + OP.get("remplace", "peau,vitrage,karman,immat")]); f = os.path.join(R, "outils", "regarde.py"); src = open(f, encoding="utf-8").read(); a = 'toles()\nif "etat" in O'; assert src.count(a) == 1
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
G = {"__file__": f, "__name__": "regarde_vu"}; exec(compile(src.split(a)[0], f, "exec"), G); base = G["base"]; SC = bpy.context.scene; t0 = time.time()
deja = {base(o.name) for o in bpy.data.objects}
with bpy.data.libraries.load(os.path.join(J, "TBM960_ENSEMBLE.blend"), link=False) as (x, y): y.objects = x.objects
for o in y.objects:
    if o is None or o.type != "MESH": 
        if o is not None and o.type in ("EMPTY", "ARMATURE"): SC.collection.objects.link(o)
        continue
    SC.collection.objects.link(o); n = base(o.name)
    if n in deja or n.startswith(("GPU", "CALE", "CHAINE", "CAISSE", "CHASSIS", "PUPITRE", "INT_", "CABLE", "MARQUAGE")): o.hide_render = True
PIE = tuple(OP["pieces"].split(",")); nr = int(OP.get("rayons", 96)); rng = np.random.default_rng(3); vu = {}; TR = ("PARE_BRISE", "HUBLOTS", "VITRE", "GLACE", "TOLE", "COUTURES", "ETIQUETTES", "Registration", "LIGHT", "invisible", "COLLISION")
for etat in OP.get("etats", "|cabine:1,pilote:1,soute:1,capot:1,oxygene:1").split("|"):
    G["pose_etat"](G["lit"](etat)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, k = [], [], 0; C = {}
    for o in SC.objects:
        if o.type != "MESH" or o.hide_render or not o.data.polygons: continue
        q = next((m for m in o.data.materials if m), None); q = q.name if q else ""; cible = base(o.name).startswith(PIE)
        if any(t in q for t in TR) and not cible: continue
        e = o.evaluated_get(dg) if o.modifiers else o; me = e.data; M = np.array(o.matrix_world); n = len(me.vertices); P = np.empty(3 * n, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.empty(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
        if cible: d = [list(p.vertices) for p in me.polygons]; C[base(o.name)] = (np.array([P[v].mean(0) for v in d]), np.array([(M[:3, :3] @ np.array(p.normal)) for p in me.polygons]))
        if any(t_ in q for t_ in TR): continue
        V.append(P); F.append(t + k); k += n
    ar = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); print("etat", etat or "ferme", "triangles", sum(map(len, F)), "%.0f s" % (time.time() - t0), flush=True)
    for nom, (c, n) in C.items():
        s = vu.setdefault(nom, np.zeros(len(c), int))
        for i in range(len(c)):
            nn = n[i] / max(np.linalg.norm(n[i]), 1e-9); D = rng.normal(size=(nr, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); D = D + nn * 1.02; D /= np.linalg.norm(D, axis=1, keepdims=True); p = Vector(c[i] + nn * 2e-4)
            for d in D:
                h = ar.ray_cast(p, Vector(d), 30.0)
                if h[0] is None: s[i] += 1; break
json.dump({k: v.tolist() for k, v in vu.items()}, open(OUT, "w"))
for k, v in sorted(vu.items(), key=lambda x: -len(x[1])): print("%-32s faces %5d vues %5d (%.0f %%)" % (k, len(v), (v > 0).sum(), 100 * (v > 0).mean()))
print("fini %.0f s" % (time.time() - t0))
