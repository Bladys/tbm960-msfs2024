# -*- coding: utf-8 -*-
"""Lecture seule : cassures de normales entre pieces de peau du bout d'aile, pieces proches de points vus sur les images."""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
import bpy, numpy as np
IN = .0254
bpy.ops.wm.open_mainfile(filepath=R + "/essais/juge_ailes/projet/TBM960_AILES.blend")
L = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o: continue
    me = o.data; n = len(me.vertices); c = np.zeros(n * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    if n: L.append((o, c, c.min(0), c.max(0)))
print("=== PIECES PRES DES POINTS (nom, module, boite en pouces)")
for nom, p, r in (("bouchon_droit", (-197, 3, -149), 9), ("sous_feux", (238, 0, -136), 4), ("sous_feux2", (233, 0, -135), 4)):
    for o, c, lo, hi in L:
        d = np.sqrt((np.maximum(np.maximum(lo - p, p - hi), 0) ** 2).sum())
        if d < r and (hi - lo).max() < 30: print(nom, o.name, o.get("module"), np.round(lo, 1).tolist(), np.round(hi, 1).tolist())
print("=== CASSURES DE NORMALES ENTRE PIECES DE PEAU (sommets confondus a .02 in)")
S = []
for o, c, lo, hi in L:
    if o.get("cote", "") == "d" or o.get("module") not in ("peau", "saumon"): continue
    if not any(o.name.startswith(s) for s in ("AILE_EXTRADOS", "AILE_INTRADOS", "AILE_BOUDIN", "SAUMON_")) or (hi - lo).max() < 4: continue
    me = o.data; cn = np.array([v.vector for v in me.corner_normals]); B = np.array(o.matrix_world)[:3, :3]; cn = cn @ np.linalg.inv(B); cn /= np.linalg.norm(cn, axis=1)[:, None]; cn = np.stack([cn[:, 0], cn[:, 2], -cn[:, 1]], 1)
    lv = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); S.append((o.name, c[lv], cn))
P = np.concatenate([s[1] for s in S]); N = np.concatenate([s[2] for s in S]); I = np.concatenate([np.full(len(s[1]), k) for k, s in enumerate(S)]); noms = [s[0] for s in S]
cle = {}
for i, p in enumerate(np.round(P / .02).astype(int)): cle.setdefault(tuple(p), []).append(i)
W = {}
for ids in cle.values():
    for i in ids:
        best = {}
        for j in ids:
            if I[j] <= I[i]: continue
            a = np.degrees(np.arccos(np.clip(N[i] @ N[j], -1, 1))); best[I[j]] = min(best.get(I[j], 999), a)
        for k, a in best.items():
            if a < 60: W.setdefault((noms[I[i]], noms[k]), []).append((a, P[i]))
for k, v in sorted(W.items(), key=lambda z: -np.percentile([a for a, _ in z[1]], 90)):
    A = np.array([a for a, _ in v]); w = v[int(A.argmax())]
    if np.percentile(A, 90) > 2.5: print("%-26s %-26s n=%4d med %4.1f p90 %5.1f max %5.1f en %s" % (k[0], k[1], len(A), np.median(A), np.percentile(A, 90), A.max(), np.round(w[1], 1).tolist()))
