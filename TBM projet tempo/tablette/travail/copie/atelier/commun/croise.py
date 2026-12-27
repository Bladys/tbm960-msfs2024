# -*- coding: utf-8 -*-
"""Croisements REELS (triangle contre triangle) entre pieces, dans plusieurs etats : pas de faux contact derriere les coques ouvertes, contrairement a collisions.py.
blender -b --python croise.py -- <ensemble.blend> [module=a,b : au moins une piece de ces modules] [piece=PREFIXE,...] [etats=<jeu de FA.JEUX>|tout|"volet:.3/train:.5,amorti:.8"] [fixes=1 : aussi les paires du meme groupe, au repos, entre modules differents] [cote=g|d] [mini=1] [saute=PREFIXE,...]
Pour chaque paire : etats touches, pire etat, nombre de couples de triangles, boite du croisement en pouces (x, y, a). Une vis enfoncee dans sa tole ou un axe dans son palier sont normaux : c'est a toi de trier."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; COTE = Q.get("cote", "g"); MOD = [m for m in Q.get("module", "").split(",") if m]; PC = [m for m in Q.get("piece", "").split(",") if m]; SAUTE = [m for m in Q.get("saute", "").split(",") if m]; MINI = int(Q.get("mini", 1))
J = getattr(FA, "JEUX", {}); q = Q.get("etats", "")
if q in J: E = list(J[q])
elif q == "tout": E = [("%s %s" % (n, a), b) for n, L in J.items() for a, b in L]
elif q: E = [(z, dict((k, float(v)) for k, v in (z2.split(":") for z2 in z.split(",")))) for z in q.split("/")]
else: E = [("repos", {})]
P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o.get("cote", "") not in ("", COTE) or any(o.name.startswith(s) for s in SAUTE): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t)
    if len(t): P.append(dict(nom=o.name, os=o["os"] if o["os"] in K.GROUPES or o["os"] in K.CHAINES else FA.RACINE, mod=o.get("module", ""), co=c, tri=t.reshape(-1, 3)))
mien = lambda p: (not MOD and not PC) or p["mod"] in MOD or any(p["nom"].startswith(s) for s in PC)
R = {}; print("pieces", len(P), "; etats", len(E), flush=True)
for n_, (nom, et) in enumerate(E):
    e = {**FA.CLES, **et}; M = K.etat(**e)
    for p in P:
        if p["os"] in K.CHAINES: c = K.deforme(p["os"], e[K.CHAINES[p["os"]]["cle"]], p["co"], M)
        else: m = np.asarray(M.get(p["os"], np.eye(4))); c = p["co"] @ m[:3, :3].T + m[:3, 3]
        p["c"], p["lo"], p["hi"], p["b"] = c, c.min(0), c.max(0), None
    LO = np.array([p["lo"] for p in P]); HI = np.array([p["hi"] for p in P])
    for i, p in enumerate(P):
        k = np.nonzero(((LO[i + 1:] <= HI[i]) & (HI[i + 1:] >= LO[i])).all(1))[0] + i + 1
        for j in k:
            r = P[j]
            if not (mien(p) or mien(r)): continue
            if p["os"] == r["os"] and (n_ > 0 or "fixes" not in Q or p["mod"] == r["mod"]): continue
            for z in (p, r):
                if z["b"] is None: z["b"] = BVHTree.FromPolygons(z["c"].tolist(), z["tri"].tolist())
            L = p["b"].overlap(r["b"])
            if len(L) < MINI: continue
            X = np.concatenate([p["c"][p["tri"][sorted({a for a, _ in L})]].mean(1), r["c"][r["tri"][sorted({b for _, b in L})]].mean(1)]); w = R.setdefault((p["nom"], r["nom"]), []); w.append((nom, len(L), X.min(0).round(2).tolist(), X.max(0).round(2).tolist()))
for (a, b), L in sorted(R.items(), key=lambda z: -max(x[1] for x in z[1])):
    w = max(L, key=lambda x: x[1]); print("CROISE %-28s %-28s %2d etat(s) sur %d, pire %-16s %4d couples, boite %s .. %s" % (a, b, len(L), len(E), w[0], w[1], w[2], w[3]))
print("RESULTAT : %d paires se croisent" % len(R))
