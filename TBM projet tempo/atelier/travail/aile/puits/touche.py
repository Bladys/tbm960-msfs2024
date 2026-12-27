# -*- coding: utf-8 -*-
"""croisements reels de surfaces (triangles qui se coupent) entre le module puits et les autres pieces, et entre ses propres groupes : touche.py -- fichier.blend [etats=repos+train+amorti] [memes=1 : aussi deux pieces du meme groupe]"""
import sys
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.dont_write_bytecode = True; sys.path.insert(0, CO)
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o["os"] in K.CHAINES or o.get("cote", "") == "d": continue
    me = o.data; me.calc_loop_triangles(); m = np.array(o.matrix_world); v = np.array([q.co[:] for q in me.vertices]) @ m[:3, :3].T + m[:3, 3]; c = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / IN; t = np.array([q.vertices[:] for q in me.loop_triangles]); P.append((o.name, o["os"] if o["os"] in K.GROUPES else FA.RACINE, o.get("module", ""), c, t))
J = dict(FA.JEUX); J["repos"] = [("repos", {})]; vus = {}
for nom, et in sum((J[k] for k in Q.get("etats", "repos+train+amorti").split("+")), []):
    Mx = K.etat(**et); cache = {g for g, f in FA.CACHES.items() if f({**K.CLES, **et})}; W = []
    for n, g, mo, c, t in P:
        m = Mx[g]; w = c @ m[:3, :3].T + m[:3, 3]; W.append((n, g, mo, w, t, w.min(0), w.max(0), None))
    arbre = {}
    def T_(i): 
        if i not in arbre: arbre[i] = BVHTree.FromPolygons(W[i][3].tolist(), W[i][4].tolist())
        return arbre[i]
    for i, a in enumerate(W):
        if a[2] != "puits" or a[1] in cache: continue
        for j, b in enumerate(W):
            if j == i or (b[2] == "puits" and j < i) or b[1] in cache or (a[1] == b[1] and b[2] == "puits") or (a[1] == b[1] and nom != "repos" and not Q.get("memes")): continue
            if (a[5] > b[6]).any() or (b[5] > a[6]).any(): continue
            r = T_(i).overlap(T_(j))
            if r: k = np.array(sorted({x for x, _ in r})); q = a[3][a[4][k]].mean(1); vus.setdefault((a[0], b[0], a[1] == b[1]), []).append((nom, len(r), q.min(0), q.max(0)))
for (a, b, m), L in sorted(vus.items(), key=lambda x: (x[0][2], x[0][0])):
    p = max(L, key=lambda x: x[1]); print("%s %-24s %-26s %3d paires a %-12s x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f   etats : %s" % ("FIXE " if m else "MOBILE", a, b, p[1], p[0], p[2][0], p[3][0], p[2][1], p[3][1], p[2][2], p[3][2], ", ".join(x[0].replace("train ", "t").replace("amorti ", "am") for x in L)))
print("TOTAL", len(vus))
