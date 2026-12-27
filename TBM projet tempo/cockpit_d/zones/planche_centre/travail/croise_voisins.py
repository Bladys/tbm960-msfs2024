# -*- coding: utf-8 -*-
"""croise_voisins.py : mes formes basses contre les surfaces des voisines (coque : nappes.npz ; les autres : voisins.npz de coque, lecture seule). Aretes qui percent un triangle, dans les deux sens."""
import sys, json, numpy as np
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]; ARG = sys.argv[1:]; sys.argv = ["x"]
import essai as ES, construit as CN
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/"; z = np.load(D + "coque/travail/nappes.npz"); I = json.loads(z["info"].tobytes().decode()); x = np.load(D + "coque/travail/voisins.npz", allow_pickle=True); V = {}
for k, n in enumerate(I):
    if "%d_b_v" % k in z.files: Q = z["%d_b_q" % k]; V.setdefault("coque/" + n["noeud"], []).append(z["%d_b_v" % k].astype(float)[np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])])
for q in ("planche_cotes", "volants", "console", "plafond"):
    t = x[q + "|v"].astype(float)[x[q + "|t"]]; nm = x[q + "|n"]
    for n in np.unique(nm): V.setdefault(q + "/" + str(n), []).append(t[nm == n] if len(nm) == len(t) else t); 
V = {k: np.concatenate(v) for k, v in V.items()}; CN.HAUTES = False; CN.construit()
def aigu(T): return T[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-12]
def un(A, B):
    S0 = np.concatenate([A[:, 0], A[:, 1], A[:, 2]]); S1 = np.concatenate([A[:, 1], A[:, 2], A[:, 0]]); r = []; e1, e2 = B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]
    for i in range(0, len(S0), 300):
        o = S0[i:i + 300, None]; d = S1[i:i + 300, None] - o; p = np.cross(d, e2[None]); det = (e1[None] * p).sum(-1); ok = np.abs(det) > 1e-14; iv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - B[None, :, 0]; u = (s * p).sum(-1) * iv; q = np.cross(s, e1[None]); w = (d * q).sum(-1) * iv; t = (e2[None] * q).sum(-1) * iv; h = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-6) & (t < 1 - 1e-6); ii, jj = np.nonzero(h); r += [S0[i + a] + t[a, b] * (S1[i + a] - S0[i + a]) for a, b in zip(ii, jj)]
    return r
tot = 0
for o in ES.OBJ:
    if o.ou != "BAS" or o.name.endswith(("_GRAV", "_GRAVURES")): continue
    W = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]; T = aigu(np.array([(W[g[0]], W[g[k]], W[g[k + 1]]) for g in o.piece.f for k in range(1, len(g) - 1)])); lo, hi = T.min((0, 1)), T.max((0, 1))
    for n, B in V.items():
        g = (B.max(1) >= lo).all(1) & (B.min(1) <= hi).all(1)
        if not g.any(): continue
        B_ = aigu(B[g]); b0, b1 = B_.min((0, 1)), B_.max((0, 1)); A_ = T[(T.max(1) >= b0).all(1) & (T.min(1) <= b1).all(1)]
        if not len(A_): continue
        X = un(A_, B_) + un(B_, A_)
        if X: X = np.array(X); tot += len(X); print("%-26s x %-28s %3d, de %s a %s" % (o.name, n, len(X), X.min(0).round(2).tolist(), X.max(0).round(2).tolist()))
print("total", tot)
