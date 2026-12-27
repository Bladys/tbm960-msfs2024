# -*- coding: utf-8 -*-
"""Controle propre aux etiquettes (essai, hors livraison) : collisions.py et croise.py les ignorent.
blender -b --python couvre.py -- <ensemble.blend> [prefixe=gb23_mar]
Pour chaque etiquette et chaque etat des commandes : 1) la tole porteuse passe-t-elle devant elle (etiquette enfoncee) ; 2) une autre piece la traverse-t-elle ou la touche-t-elle (moins de 3 mm devant) ; 3) part cachee par une piece a moins de 60 mm."""
import sys, os
sys.dont_write_bytecode = True
sys.path[:0] = [p for p in os.environ.get("PYTHONPATH", "").split(";") if p]
import chemin, famille as FA
import file_attente
import bpy, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; PR = "ETIQUETTE_" + Q.get("prefixe", "GB23_MAR")
P, L = [], []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    et = o.name.startswith("ETIQUETTE_")
    if et and not o.name.startswith(PR): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); os_ = o.get("os", FA.RACINE)
    d = dict(nom=o.name, os=os_ if os_ in K.GROUPES or os_ in K.CHAINES else FA.RACINE, co=c, tri=t, ob=o)
    (L if et else P).append(d)
print("etiquettes", len(L), "; pieces", len(P)); print("proprietes d'une etiquette :", {k: L[0]["ob"][k] for k in L[0]["ob"].keys() if not isinstance(L[0]["ob"][k], (bytes,))} if L else None)
w = np.array([(i / 6, j / 6, 1 - i / 6 - j / 6) for i in range(7) for j in range(7 - i)])
for l in L:
    a = l["co"][l["tri"]]; l["s"] = np.einsum("kv,tvc->tkc", w, a).reshape(-1, 3); n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; l["n"] = np.repeat(n, len(w), 0)
E = [("repos", {})] + sum(FA.JEUX.values(), []); R = {}
for nom, et in E:
    e = {**FA.CLES, **et}; M = K.etat(**e); cache = {g for g, f in FA.CACHES.items() if f(e)}
    for p in P:
        if p["os"] in K.CHAINES: c = K.deforme(p["os"], e[K.CHAINES[p["os"]]["cle"]], p["co"], M)
        else: m = np.asarray(M.get(p["os"], np.eye(4))); c = p["co"] @ m[:3, :3].T + m[:3, 3]
        p["lo"], p["hi"], p["b"], p["c"] = c.min(0), c.max(0), None, c
    for l in L:
        m = np.asarray(M.get(l["os"], np.eye(4))); s = l["s"] @ m[:3, :3].T + m[:3, 3]; n = l["n"] @ m[:3, :3].T
        for p in P:
            if p["os"] in cache: continue
            a, b = np.minimum(s, s + n * 2.4).min(0) - .1, np.maximum(s, s + n * 2.4).max(0) + .1
            if (p["lo"] > b).any() or (p["hi"] < a).any(): continue
            if p["b"] is None: p["b"] = BVHTree.FromPolygons(p["c"].tolist(), p["tri"].tolist())
            t = np.array([(lambda h: h[3] if h[0] is not None else 9.0)(p["b"].ray_cast(Vector(x - y * .002), Vector(y), 2.4)) for x, y in zip(s, n)])
            pres, loin = float((t < .118).mean()), float((t < 2.4).mean())
            if loin > 0:
                k = (l["nom"], p["nom"]); v = R.setdefault(k, [0, 0, "", 9.0, 0]); v[4] += 1; v[3] = min(v[3], float(t.min()))
                if pres > v[0]: v[0] = pres
                if loin > v[1]: v[1], v[2] = loin, nom
print("%d etats" % len(E)); print("%-34s %-28s %9s %9s %8s  %s" % ("etiquette", "piece devant", "< 3 mm", "< 60 mm", "au plus pres mm", "pire etat (nombre d'etats)"))
for (a, b), v in sorted(R.items(), key=lambda q: (-q[1][0], -q[1][1])): print("%-34s %-28s %8.1f%% %8.1f%% %8.1f  %s (%d)" % (a[10:], b, 100 * v[0], 100 * v[1], v[3] * 25.4, v[2], v[4]))
