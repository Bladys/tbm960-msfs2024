# -*- coding: utf-8 -*-
"""etire.py [noeud...] : deformation des coordonnees de texture de la forme basse. Pour chaque ilot-finition : part de surface ou la finesse tombe sous 0,6 de la moyenne dans un sens, et ou."""
import sys, json, numpy as np
A = np.load("../brouillon/pieces_0.npz")
for k, par, fins in json.loads(bytes(A["__j"]).decode()):
    if sys.argv[1:] and k not in sys.argv[1:]: continue
    v = A[k + "|v"]; n = A[k + "|n"]; f = A[k + "|f"]; u = A[k + "|u"].reshape(-1, 2); m = A[k + "|m"]; o = np.r_[0, np.cumsum(n)]; R = []
    for i in range(len(n)):
        for j in range(1, n[i] - 1):
            c = [o[i], o[i] + j, o[i] + j + 1]; p = v[f[c]]; q = u[c]; a, b = p[1] - p[0], p[2] - p[0]; w = np.linalg.norm(np.cross(a, b)) / 2
            if w < 1e-3: continue
            e1 = a / max(np.linalg.norm(a), 1e-9); e2 = b - (b @ e1) * e1; e2 = e2 / max(np.linalg.norm(e2), 1e-9); P = np.array([[a @ e1, b @ e1], [a @ e2, b @ e2]]); J = np.stack([q[1] - q[0], q[2] - q[0]], 1) @ np.linalg.inv(P); s = np.linalg.svd(J, compute_uv=False); R.append((m[i], w, s[0], s[1], *p.mean(0)))
    R = np.array(R)
    for z in range(len(fins)):
        r = R[R[:, 0] == z]
        if not len(r) or r[:, 1].sum() < 30: continue
        med = np.sqrt((r[:, 2] * r[:, 3] * r[:, 1]).sum() / r[:, 1].sum()); g = r[:, 3] / med < .6; pa = r[g, 1].sum() / r[:, 1].sum()
        if pa > .01: w = r[g]; w = w[np.argsort(-w[:, 1] * (1 - w[:, 3]))][:4]; print("%-15s %-18s %6.0f mm2 ; trop serre sur %4.1f %% ; pires : %s" % (k, fins[z], r[:, 1].sum(), 100 * pa, ["%d mm2 x%.2f/%.2f en %s" % (x[1], x[2], x[3], x[4:].round(0).tolist()) for x in w]))
