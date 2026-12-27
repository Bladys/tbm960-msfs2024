# Calage rapide de N960MR : 1) chaque camera seule sur les points deja mesures et les hublots ; 2) points nouveaux par croisement ; 3) reglage commun, jacobienne creuse.
import json, sys, time, numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
from scipy.spatial.transform import Rotation as R
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from liens_mr import P, REF, SREF, HUB, S
CAM = ["M1", "M2", "M3", "M4"]; NOMS = list(P); PAS = 6
DEF = {w: K.deforme(w, .24, 1.31) for w in ("F1", "F2", "F3", "R1", "R2", "R3", "R4")}
def camera(q): return np.r_[q[:7], 500., 333.5, q[7], 0.]
def ehub(c, k):
    r = []
    for (kk, w), b in HUB.items():
        if kk != k: continue
        uv, z = K.proj(c, DEF[w]); q = np.r_[uv.min(0), uv.max(0)]
        r += [(0. if v is None else (q[j] - v / S) / 4.) for j, v in enumerate(b)]
        r.append(0. if z.min() > 2 else 30.)
    return r
def r1(q, k):
    c = camera(q); r = []
    for n in REF:
        if k in P[n]:
            uv, z = K.proj(c, np.array(REF[n])); s = 3. if n.startswith("ecran") else 1.5
            r += list((uv[0] - np.array(P[n][k]) / S) / s); r.append(0. if z[0] > 2 else 30.)
    r += ehub(c, k); r += [q[7] / .03, (q[6] - 480) / 120]
    r = np.array(r, float); return np.arctan(r / 4) * 4
def w0(yaw, pit): return (R.from_euler("x", np.radians(pit)) * R.from_euler("y", np.radians(yaw))).as_rotvec()
XS = np.array([2, 2, 2, .03, .03, .03, 40, .02])
DEP = {"M1": [([0, 18, -236], y, p) for y in (-6, 0, 6) for p in (-8, 0, 8, 16)], "M2": [([0, 20, -146], y, p) for y in (174, 180, 186) for p in (-8, 0, 8, 16)],
       "M3": [([12, 20, -232], y, p) for y in (-60, -45, -30, 30, 45, 60) for p in (-12, 0, 12)], "M4": [([14, 17, -206], y, p) for y in (-100, -90, -80, 80, 90, 100) for p in (-12, 0, 12)]}
if __name__ == "__main__":
    t0 = time.time(); Q = {}
    for k in CAM:
        best = None
        for C, y, p in DEP[k]:
            s = least_squares(r1, np.r_[C, w0(y, p), 480., 0.], args=(k,), x_scale=XS, max_nfev=120)
            if best is None or s.cost < best.cost: best = s
        Q[k] = best.x; c = camera(best.x)
        print(k, "cout %.1f" % best.cost, "C", best.x[:3].round(2), "w", best.x[3:6].round(3), "f %.0f k1 %.3f" % (best.x[6], best.x[7]), "| %.0f s" % (time.time() - t0))
        print("   ", {n: (K.proj(c, np.array(REF[n]))[0][0] - np.array(P[n][k]) / S).round(1).tolist() for n in REF if k in P[n]})
        for (kk, w), b in HUB.items():
            if kk == k: u = K.proj(c, DEF[w])[0]; print("   ", w, [None if v is None else round(float(q - v / S), 1) for q, v in zip(np.r_[u.min(0), u.max(0)], b)], flush=True)
    X0 = []
    for n in NOMS:
        if n in REF: X0.append(REF[n]); continue
        A = np.zeros((3, 3)); b = np.zeros(3)
        for k, uv in P[n].items():
            c = camera(Q[k]); d = K.rayon(c, np.array(uv) / S)[0]; M = np.eye(3) - np.outer(d, d); A += M; b += M @ c[:3]
        X0.append(np.linalg.solve(A + 1e-6 * np.eye(3), b + 1e-6 * np.array([-10., 5., -200.])))
    X0 = np.clip(np.array(X0, float), [-28, -18, -300], [28, 40, -120])
    lignes = [(n, k) for n in NOMS for k in P[n]]
    def res(p, det=False):
        cam = {k: camera(p[8 * i:8 * i + 8]) for i, k in enumerate(CAM)}; X = p[32:].reshape(-1, 3); r = []; D = {}
        for n, k in lignes:
            uv, z = K.proj(cam[k], X[NOMS.index(n)]); e = uv[0] - np.array(P[n][k]) / S; r += list(np.arctan(e / 1.5 / 3) * 3); D.setdefault(n, {})[k] = e.round(1).tolist()
        for i, n in enumerate(NOMS): r += list((X[i] - np.array(REF[n])) / np.array(SREF.get(n, (.35, .35, .6)))) if n in REF else list((X[i] - [0, 8, -200]) / 200.)
        for i, k in enumerate(CAM): r += list(np.arctan(np.array(ehub(cam[k], k)) / 3) * 3) + [p[8 * i + 7] / .03, (p[8 * i + 6] - 480) / 120]
        return D if det else np.array(r, float)
    p0 = np.r_[np.concatenate([Q[k] for k in CAM]), X0.ravel()]; m = len(res(p0)); N = len(p0); Sp = lil_matrix((m, N), dtype=int); j = 0
    for n, k in lignes: i = CAM.index(k); h = NOMS.index(n); Sp[j:j + 2, 8 * i:8 * i + 8] = 1; Sp[j:j + 2, 32 + 3 * h:35 + 3 * h] = 1; j += 2
    for i in range(len(NOMS)): Sp[j:j + 3, 32 + 3 * i:35 + 3 * i] = 1; j += 3
    for i, k in enumerate(CAM): L = len(ehub(camera(Q[k]), k)) + 2; Sp[j:j + L, 8 * i:8 * i + 8] = 1; j += L
    assert j == m
    s = least_squares(res, p0, x_scale=np.r_[np.tile(XS, 4), np.ones(3 * len(NOMS)) * 4], jac_sparsity=Sp, max_nfev=300); p = s.x
    J = s.jac.toarray() if hasattr(s.jac, "toarray") else s.jac; sd = np.sqrt(np.maximum(np.diag(np.linalg.pinv(J.T @ J)), 0)); D = res(p, True); print("commun : cout %.1f, %.0f s" % (s.cost, time.time() - t0))
    for i, n in enumerate(CAM): print(n, "C", p[8 * i:8 * i + 3].round(2), "f %.0f k1 %.3f" % (p[8 * i + 6], p[8 * i + 7]), "+/-", sd[8 * i:8 * i + 3].round(2))
    X = p[32:].reshape(-1, 3); sx = sd[32:].reshape(-1, 3)
    for i, n in enumerate(NOMS): print("%-18s %s +/- %s | %s" % (n, X[i].round(2), sx[i].round(2), D[n]))
    json.dump({n: camera(p[8 * i:8 * i + 8]).tolist() for i, n in enumerate(CAM)} | {"X": {n: X[i].tolist() for i, n in enumerate(NOMS)}, "sd": {n: sx[i].tolist() for i, n in enumerate(NOMS)}}, open(K.W + "mr_cam.json", "w"), indent=0)
