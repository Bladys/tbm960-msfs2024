# -*- coding: utf-8 -*-
"""Places et tailles reelles des marquages du modele de la personne, par ses coordonnees de texture (essai, hors livraison).
Pour chaque grand polygone : boite dans la planche (pixels, y vers le bas), centre et normale dans le repere du chariot (mm), et mm par pixel."""
import bpy, sys, json, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); T = 2048; S = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    B = np.array(o.matrix_world); me = o.data; uv = me.uv_layers[0].data
    for p in me.polygons:
        P = np.array([me.vertices[v].co for v in p.vertices]) @ B[:3, :3].T + B[:3, 3]; P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1) * 1000; U = np.array([uv[i].uv for i in p.loop_indices]) * T; U[:, 1] = T - U[:, 1]
        lo, hi = U.min(0), U.max(0)
        if (hi - lo).min() < 24: continue
        X, r, *_ = np.linalg.lstsq(np.c_[U, np.ones(len(U))], P, rcond=None); e = np.abs(np.c_[U, np.ones(len(U))] @ X - P).max(); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n) + 1e-9
        S.append(dict(piece=o.name.split("•")[1].strip()[:18] if "•" in o.name else o.name, uv=[*lo.round(1).tolist(), *hi.round(1).tolist()], X=X.tolist(), n=n.round(3).tolist(), c=P.mean(0).round(1).tolist(), e=float(e)))
json.dump(S, open(A[1], "w")); S.sort(key=lambda s: (s["uv"][2] - s["uv"][0]) * (s["uv"][1] - s["uv"][3]))
for s in S[:46]: X = np.array(s["X"]); print("%-18s px x %6.0f..%-6.0f y %6.0f..%-6.0f centre (%5.0f %5.0f %5.0f) n %s  mm/px %.3f %.3f  ecart %.2f" % (s["piece"], s["uv"][0], s["uv"][2], s["uv"][1], s["uv"][3], *s["c"], s["n"], np.linalg.norm(X[0]), np.linalg.norm(X[1]), s["e"]))
