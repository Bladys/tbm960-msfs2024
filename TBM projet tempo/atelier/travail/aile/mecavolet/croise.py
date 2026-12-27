# -*- coding: utf-8 -*-
"""croisements reels de triangles entre les pieces de mecavolet et les autres (ou entre groupes du module), en plusieurs etats ; boite de l'intersection en mm dans le repere du rail le plus proche. croise.py -- fichier.blend [entre=1]"""
import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K, cotes_aile as G
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or o.name.startswith("decor") or "os" not in o or o["os"] in K.CHAINES or o.get("cote") == "d": continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t): P.append(dict(nom=o.name, os=o["os"] if o["os"] in K.GROUPES else FA.RACINE, mien=o.name.startswith("MVOLET"), co=c, tri=t))
R = {}
for v in (0.0, .05, .1, .2, .294, .45, .6, .8, 1.0):
    M = K.etat(volet=v)
    for p in P: m = M[p["os"]]; p["c"] = p["co"] @ m[:3, :3].T + m[:3, 3]; p["t"] = BVHTree.FromPolygons(p["c"].tolist(), p["tri"].tolist()); p["lo"], p["hi"] = p["c"].min(0), p["c"].max(0)
    for i, p in enumerate(P):
        for q in P[i + 1:]:
            if not (p["mien"] or q["mien"]) or (p["mien"] and q["mien"] and not Q.get("entre")): continue
            if p["os"] == q["os"] and v > 0 or p["mien"] and q["mien"] and p["os"] == q["os"]: continue
            if np.any(p["lo"] > q["hi"]) or np.any(q["lo"] > p["hi"]): continue
            L = p["t"].overlap(q["t"])
            if not L: continue
            a, b = (p, q) if p["mien"] else (q, p); f = [x[0] if p["mien"] else x[1] for x in L]; X = a["c"][a["tri"][f]].mean(1); k = min("ICE", key=lambda k: abs(float(X[:, 0].mean()) - G.RAILS[k].x)); S = np.array([G.RAILS[k].sht(x) for x in X]); R.setdefault((a["nom"][7:], b["nom"]), []).append((v, len(L), k, S.min(0), S.max(0)))
for (a, b), L in sorted(R.items()):
    w = max(L, key=lambda x: x[1]); print("%-18s x %-26s etats %-34s pire %.2f : %4d paires, rail %s s %.0f..%.0f h %.0f..%.0f t %.0f..%.0f" % (a, b.replace("MVOLET_", "~"), " ".join("%g" % x[0] for x in L), w[0], w[1], w[2], w[3][0], w[4][0], w[3][1], w[4][1], w[3][2], w[4][2]))
