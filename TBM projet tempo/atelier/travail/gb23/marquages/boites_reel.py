# -*- coding: utf-8 -*-
"""Boites de clic contre les pieces reellement construites (essai, hors livraison).
blender -b --python boites_reel.py -- <ensemble.blend> <dossier de boites_clic.py>
Pour chaque boite, dans l'etat ou elle est montree : la piece visee y est-elle, et de combien la boite la depasse ; quelles autres pieces y entrent ; vue de l'exterieur, quelle part de la boite passe devant tout le reste (sinon le clic tombe sur la piece de devant)."""
import sys, os
sys.dont_write_bytecode = True
sys.path[:0] = [p for p in os.environ.get("PYTHONPATH", "").split(";") if p]
A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1])
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
import boites_clic as BC
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[0]); P = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE_"): continue
    B = np.array(o.matrix_world); c = np.array([v.co for v in o.data.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; o.data.calc_loop_triangles(); t = [tuple(x.vertices) for x in o.data.loop_triangles]; g = o["os"]
    P.append(dict(nom=o.name, os=g if g in K.GROUPES or g in K.CHAINES else FA.RACINE, co=c, tri=t))
F, O = {}, dict(capot=1.0, timon=1.0); BA = dict(timon=1.0)
CIBLES = {"CLIC_CAPOT_G": (F, ("CAR_CAPOT",), (1, 0, 0)), "CLIC_CAPOT_D": (F, ("CAR_CAPOT",), (-1, 0, 0)), "CLIC_CAPOT_DESSUS": (F, ("CAR_CAPOT",), (0, 1, 0)), "CLIC_CAPOT_LEVE": (O, ("CAR_CAPOT",), (-1, 0, 0)), "CLIC_TIMON_DRESSE": (F, ("CHA_TIMON",), (0, .4, 1)), "CLIC_TIMON_BAISSE": (BA, ("CHA_TIMON",), (0, 1, .3)),
          "CLIC_CLE": (F, ("PUP_CLE",), (-1, .1, 0)), "CLIC_DC": (F, ("PUP_BOUTON_DC", "PUP_VOYANT_DC"), (-.607, .794, 0)), "CLIC_AC": (F, ("PUP_BOUTON_AC", "PUP_VOYANT_AC"), (-.607, .794, 0)), "CLIC_RESET": (F, ("PUP_BOUTON_RESET",), (-.607, .794, 0)), "CLIC_ARRET": (F, ("PUP_ARRET",), (0, 1, 0)), "CLIC_CABLE": (F, ("CAB_",), (0, 0, -1))}
for n, (et, cible, d) in CIBLES.items():
    e = {**FA.CLES, **et}; M = K.etat(**e); b = np.array(BC.MM[n], float) / 25.4; lo, hi = b[:, 0], b[:, 1]; V, T, N, k = [], [], [], 0; dans = {}; bc = []; ca = {g for g, f in FA.CACHES.items() if f(e)}
    for p in P:
        if p["os"] in ca: continue
        if p["os"] in K.CHAINES: c = K.deforme(p["os"], e[K.CHAINES[p["os"]]["cle"]], p["co"], M)
        else: m = np.asarray(M.get(p["os"], np.eye(4))); c = p["co"] @ m[:3, :3].T + m[:3, 3]
        q = c[np.array(p["tri"])].mean(1); i = int(np.all((q > lo) & (q < hi), 1).sum())
        if i: dans[p["nom"]] = i
        if any(p["nom"].startswith(s) for s in cible): bc.append((p["nom"], c.min(0), c.max(0)))
        V += c.tolist(); T += [[k + x for x in t] for t in p["tri"]]; N += [p["nom"]] * len(p["tri"]); k += len(c)
    B = BVHTree.FromPolygons(V, T); d = np.array(d, float); d /= np.linalg.norm(d); r = np.random.default_rng(1); S = lo + (hi - lo) * r.random((600, 3)); dev = {}; libre = 0
    for s in S:                                                                  # rayon venu de l'exterieur : entre-t-il dans la boite avant de toucher une piece ?
        o = s + d * 40; h = B.ray_cast(Vector(o), Vector(-d), 80); t0 = h[3] if h[0] is not None else 99; u = np.where(np.abs(d) > 1e-9, d, 1e-9); a_, b_ = (lo - o) / -u, (hi - o) / -u; te = np.minimum(a_, b_).max()
        if te <= t0 + .02: libre += 1
        else: dev[N[h[2]]] = dev.get(N[h[2]], 0) + 1
    print("%-18s devant tout : %3.0f %%  %s" % (n, libre / 6, {q: "%d %%" % (v / 6) for q, v in sorted(dev.items(), key=lambda z: -z[1])[:3]})); print("    dedans :", dict(sorted(dans.items(), key=lambda z: -z[1])[:7]))
    for q, l_, h_ in bc[:6]: print("    %-24s x %6.1f..%-6.1f h %6.1f..%-6.1f a %6.1f..%-6.1f mm %s" % (q, *[v * 25.4 for i in range(3) for v in (l_[i], h_[i])], "" if n in ("CLIC_CAPOT_G", "CLIC_CAPOT_D", "CLIC_CAPOT_DESSUS", "CLIC_CABLE") else "tout dedans" if (l_ >= lo - .001).all() and (h_ <= hi + .001).all() else "depasse de %s mm" % np.maximum(np.maximum(lo - l_, h_ - hi), 0).__mul__(25.4).round(1).tolist()))
