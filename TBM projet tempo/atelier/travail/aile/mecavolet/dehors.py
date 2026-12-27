# -*- coding: utf-8 -*-
"""ce qui depasse des carenages : pour chaque piece du mecanisme, aux etats choisis, points sous la peau et hors de la section des coques (mm). dehors.py -- fichier.blend"""
import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, math, mouvement as K, cotes_aile as G, pieces_aile_mecavolet as M
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; ET = [float(x) for x in (A[1].split(",") if len(A) > 1 else "0,.1,.294,.6,1".split(","))]
C = {(k, m): M.coque(k, m) for k in "ICE" for m in ("fixe", "mobile")}
def signe(poly, q):
    """distance du point q (t, h) au polygone ouvert ferme par le haut ; > 0 dehors"""
    a = poly; b = np.roll(poly, -1, 0); d = b - a; w = q - a; l = np.clip((w * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1); r = np.linalg.norm(w - l[:, None] * d, axis=1)[:-1].min(); ins = False
    for (x0, y0), (x1, y1) in zip(a, b):
        if (y0 > q[1]) != (y1 > q[1]) and q[0] < (x1 - x0) * (q[1] - y0) / (y1 - y0) + x0: ins = not ins
    return -r if ins else r
def coupe(P, s):
    j = P.shape[1] // 2
    if not (P[0, j, 0] <= s <= P[-1, :, 0].max()): return None
    out = []
    for q in range(P.shape[1]):
        x = P[:, q, 0]
        if s > x[-1]: continue
        i = int(np.clip(np.searchsorted(x, s) - 1, 0, len(x) - 2)); u = np.clip((s - x[i]) / (x[i + 1] - x[i]), 0, 1); out.append((P[i, q, 2] * (1 - u) + P[i + 1, q, 2] * u, P[i, q, 1] * (1 - u) + P[i + 1, q, 1] * u))
    return np.array(out) if len(out) > 5 else None
P = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("MVOLET_") or "CARENAGE" in o.name or o.get("cote") == "d" or "BIELLE" in o.name: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; e = np.array([v.vertices[:] for v in me.edges]); c = np.concatenate([c, (c[e[:, 0]] + c[e[:, 1]]) / 2]); P.append((o.name[7:], o["os"] if o["os"] in K.GROUPES else FA.RACINE, c))
for v in ET:
    X = K.etat(volet=v); Mv = np.linalg.inv(X["VOLET"])
    for nom, os_, c in P:
        w = c @ X[os_][:3, :3].T + X[os_][:3, 3]; k = min("ICE", key=lambda k: abs(float(np.median(w[:, 0])) - G.RAILS[k].x)); res = {}
        for m in ("fixe", "mobile"):
            q = w if m == "fixe" else w @ Mv[:3, :3].T + Mv[:3, 3]; S = np.array([G.RAILS[k].sht(x) for x in q]); S = S[np.abs(S[:, 2]) < 90]
            if not len(S): continue
            hp = M.h_peau(k, S[:, 0], S[:, 2]); S = S[S[:, 1] < hp - 3.2]; L = []
            for s, h, t in S:
                if m == "fixe" and s > -10 or m == "mobile" and s < 0: continue
                if v > 0 and m == "mobile" and False: continue
                pol = coupe(C[k, m], s)
                if pol is None: L.append((99 if m == "mobile" else -99, s, h, t)); continue
                L.append((signe(pol, np.array([t, h])), s, h, t))
            L = [x for x in L if -50 < x[0] < 90]
            if L: z = max(L); n = sum(x[0] > -2.4 for x in L); res[m] = "%s %+.1f mm en s %.0f h %.0f t %.0f (%d points sur %d a moins de 2,4)" % (m, *z, n, len(L))
            if L and z[0] > -2.6: print("volet %.3f %-14s rail %s : %s" % (v, nom, k, res[m]))
