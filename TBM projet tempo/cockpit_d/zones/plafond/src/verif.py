# -*- coding: utf-8 -*-
"""verif.py : collisions et sens des faces de la zone sans Blender (repere les defauts en quelques secondes ; le controle du socle fait foi)."""
import sys, math, collections
sys.argv = ["apercu.py", "bas"]; import runpy, numpy as np
E = runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/src/apercu.py", run_name="__main__"); import pieces as P
S = {}
for n, ou, V, T, F in E["SCENE"]:
    if ou == "BAS" and len(T): S[n] = (np.array(V, float) * 25.4, T)
for n in list(S):                                       # morceaux reunis a leur piece dans Blender
    for s in ("_TUBE", "_CANON"):
        if n.endswith(s): a = n[:-len(s)]; V, T = S.pop(n); W, K = S[a]; S[a] = (np.vstack([W, V]), np.vstack([K, T + len(W)]))
PARC = {"SUP_002": "OFF", "SUP_006": "MINI", "SUP_035": "OFF", "SUP_033": "STBY", "DIS_001": "NORM", **{"SUP_%03d" % k: "OFF" for k in (3, 4, 5, 7, 8, 12, 13, 14, 17, 20, 21)}}


def bouge(V, m, x):
    a = np.array(m["axe"], float); a /= np.linalg.norm(a); p = np.array(m["pivot"], float) * 25.4
    if m["genre"] == "translation": return V + a * x
    t = math.radians(x); d = V - p; return p + d * math.cos(t) + np.cross(a, d) * math.sin(t) + np.outer(d @ a, a) * (1 - math.cos(t))


def croise(V1, T1, V2, T2, eps=1e-4):
    """Couples de triangles qui se traversent."""
    A, B = V1[T1], V2[T2]; a0, a1, b0, b1 = A.min(1), A.max(1), B.min(1), B.max(1); lo, hi = np.maximum(a0.min(0), b0.min(0)), np.minimum(a1.max(0), b1.max(0))
    if (lo > hi).any(): return np.zeros((0, 2), int)
    ia = np.nonzero(((a0 <= hi) & (a1 >= lo)).all(1))[0]; ib = np.nonzero(((b0 <= hi) & (b1 >= lo)).all(1))[0]
    if not len(ia) or not len(ib): return np.zeros((0, 2), int)
    k = ((a0[ia][:, None] <= b1[ib][None]) & (a1[ia][:, None] >= b0[ib][None])).all(2); i, j = np.nonzero(k); i, j = ia[i], ib[j]
    if not len(i): return np.zeros((0, 2), int)
    r = np.zeros(len(i), bool)
    for X, Y, u, w in ((A, B, i, j), (B, A, j, i)):
        t = Y[w]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        for q in range(3):
            o = X[u][:, q]; d = X[u][:, (q + 1) % 3] - o; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-9; f = 1 / np.where(ok, det, 1); s = o - t[:, 0]; a = f * (s * h).sum(1); g = np.cross(s, e1); b = f * (d * g).sum(1); c = f * (e2 * g).sum(1); r |= ok & (a > eps) & (b > eps) & (a + b < 1 - eps) & (c > eps) & (c < 1 - eps)
    return np.c_[i, j][r]


M = {m["noeud"]: m for m in P.MOUVEMENTS}; ATT = {"SUP_034_NOEUDS": "SUP_034", "SUP_024_LUM": "SUP_024", "SUP_025_LUM": "SUP_025"}
for n, k in PARC.items():
    m = M[n]; S[n] = (bouge(S[n][0], m, m["positions"][k]), S[n][1]); x = m["positions"][k]; m["positions"] = {a: v - x for a, v in m["positions"].items()}
deja = set()
for n, m in M.items():
    if n.startswith("DIS_0") and n not in ("DIS_001", "DIS_002", "DIS_009", "DIS_018", "DIS_030", "DIS_006", "DIS_005"): continue
    v = sorted(m["positions"].values()); L = sorted({v[0] + (v[-1] - v[0]) * k / 4 for k in range(5)} | set(v) | {0.0}); R_ = collections.OrderedDict()
    for x in L:
        V = bouge(S[n][0], m, x)
        for k, (W, T) in S.items():
            if k == n or ATT.get(k) == n or "_LUM" in k: continue
            c = croise(V, S[n][1], W, T)
            if len(c): R_.setdefault(k, []).append((round(x, 1), len(c)))
    for k, z in R_.items(): print("traverse", n, "/", k, z)
fixes = [k for k in S if k not in M and "_LUM" not in k]
for i, a in enumerate(fixes):
    for b in fixes[i + 1:]:
        c = croise(*S[a], *S[b])
        if len(c): print("fixes", a, "/", b, len(c))
