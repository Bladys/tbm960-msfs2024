"""Collisions entre mes formes basses (toutes positions) et les nappes basses de `coque` (travail/nappes.npz, lecture seule)."""
import runpy, numpy as np, sys, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
S, M, croise, bouge = Q["S"], Q["M"], Q["croise"], Q["bouge"]
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz", allow_pickle=True); V_, T_ = [], []; n0 = 0; ori = []
for f in z.files:
    if not f.endswith("_b_v"): continue
    i = f[:-4]; v = np.asarray(z[i + "_b_v"], float); q = np.asarray(z[i + "_b_q"], int); 
    if not len(q): continue
    V_.append(v); t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; T_.append(t + n0); ori += [int(i)] * len(t); n0 += len(v)
W = np.vstack(V_); T = np.vstack(T_); ori = np.array(ori); print("coque :", len(T), "triangles ; boite", W.min(0).round(2), W.max(0).round(2))
W = W * 25.4
tot = {}
for n, (V, K) in S.items():
    L = [0.0] if n not in M else sorted(set(M[n]["positions"].values()) | {0.0})
    for x in L:
        U = V if n not in M else bouge(V, M[n], x); c = croise(U, K, W, T)
        if len(c):
            P_ = (U[K[c[:, 0]]].mean(1) / 25.4); print("%-20s a %6.1f : %3d croisements avec nappes %s ; boite %s %s" % (n, x, len(c), sorted(set(ori[c[:, 1]].tolist()))[:6], P_.min(0).round(2), P_.max(0).round(2)))
