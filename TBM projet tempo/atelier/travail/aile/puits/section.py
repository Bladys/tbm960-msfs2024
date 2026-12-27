# -*- coding: utf-8 -*-
"""coupes planes de l'ensemble : section.py -- fichier.blend sortie.json etat axe valeurs(sep +) u0:u1 v0:v1   (axe a : u=x v=y ; axe x : u=-a v=y ; axe y : u=x v=a) ; etats separes par /"""
import sys, json
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.dont_write_bytecode = True; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); ax = "xya".index(A[3]); vals = [float(v) for v in A[4].split("+")]; u0, u1 = map(float, A[5].split(":")); v0, v1 = map(float, A[6].split(":")); S = []
def proj(p): return {2: np.stack([p[:, 0], p[:, 1]], 1), 0: np.stack([-p[:, 2], p[:, 1]], 1), 1: np.stack([p[:, 0], p[:, 2]], 1)}[ax]
GEO = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o: continue
    me = o.data; me.calc_loop_triangles(); w = np.array(o.matrix_world); v = np.array([q.co[:] for q in me.vertices]) @ w[:3, :3].T + w[:3, 3]; c = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / .0254; GEO.append((o.name, o["os"], c, np.array([q.vertices[:] for q in me.loop_triangles])))
for et in A[2].split("/"):
    M = K.etat(**({} if et == "repos" else K.lit(et.replace("=", ":"))))
    for val in vals:
        L = []
        for n, os_, c0, t in GEO:
            if os_ not in M: continue
            m = M[os_]; c = c0 @ m[:3, :3].T + m[:3, 3]; X = c[t]
            if X[..., ax].min() > val or X[..., ax].max() < val: continue
            Y = X[(X[..., ax].min(1) <= val) & (X[..., ax].max(1) >= val)]; P, K_ = [], []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                p, q = Y[:, i], Y[:, j]; s = (p[:, ax] - val) * (q[:, ax] - val) < 0; r = (val - p[s, ax]) / (q[s, ax] - p[s, ax]); P.append(p[s] + r[:, None] * (q[s] - p[s])); K_.append(np.where(s)[0])
            P = np.concatenate(P); K_ = np.concatenate(K_); o_ = np.argsort(K_, kind="stable"); P, K_ = proj(P[o_]), K_[o_]; seg = [[P[i].tolist(), P[i + 1].tolist()] for i in range(len(K_) - 1) if K_[i] == K_[i + 1]]
            seg = [s for s in seg if min(s[0][0], s[1][0]) < u1 and max(s[0][0], s[1][0]) > u0 and min(s[0][1], s[1][1]) < v1 and max(s[0][1], s[1][1]) > v0]
            if seg: L.append(dict(nom=n, seg=seg))
        S.append(dict(etat=et, val=val, L=L))
json.dump(dict(axe=A[3], u=(u0, u1), v=(v0, v1), S=S), open(A[1], "w")); print("coupes", len(S))
