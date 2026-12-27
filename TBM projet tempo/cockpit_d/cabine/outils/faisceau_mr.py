# Calage des 4 photos de N960MR, avec les points du plafond et de l'issue mesures sur F-HAHF comme appui.
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from liens_mr import P, REF, SREF, HUB, S
CAM = ["M1", "M2", "M3", "M4"]; NOMS = list(P)
Sar = np.diag([1., -1., -1.])        # regarde vers l'arriere
def camera(q): return np.r_[q[:7], 500., 333.5, q[7], 0.]
def res(p, d=.24, t=1.31, det=False):
    cam = {n: camera(p[8 * i:8 * i + 8]) for i, n in enumerate(CAM)}; X = p[32:].reshape(-1, 3); r = []; D = {}
    for i, n in enumerate(NOMS):
        for k, q in P[n].items():
            uv, z = K.proj(cam[k], X[i]); e = uv[0] - np.array(q) / S; r.append(np.arctan(e / 1.5 / 3) * 3); D.setdefault(n, {})[k] = (e).round(1).tolist()
        if n in REF: r.append((X[i] - np.array(REF[n])) / np.array(SREF.get(n, (.35, .35, .6))))
    for (k, w), b in HUB.items():
        uv, z = K.proj(cam[k], K.deforme(w, d, t)); q = np.r_[uv.min(0), uv.max(0)]; e = np.array([0. if v is None else q[j] - v / S for j, v in enumerate(b)]); r.append(np.arctan(e / 4 / 3) * 3); D[k + " " + w] = e.round(1).tolist()
    for i in range(4): r.append([(p[8 * i + 7]) / .03, (p[8 * i + 6] - 480) / 150])
    return D if det else np.concatenate([np.ravel(x) for x in r])
def w0(yaw, pit, roll=0.):
    """lacet : 0 = vers le nez, +90 = vers la droite de l'avion"""
    return (R.from_euler("z", np.radians(roll)) * R.from_euler("x", np.radians(pit)) * R.from_euler("y", np.radians(yaw))).as_rotvec()
if __name__ == "__main__":
    X0 = np.array([REF.get(n, (-15., 10., -200.)) for n in NOMS], float)
    best = None
    for y3 in (-40, -55):
        for f in (450, 560):
            q = np.concatenate([np.r_[0., 18., -238., w0(0, 8), f, 0.], np.r_[0., 24., -146., w0(180, 0), f, 0.], np.r_[15., 22., -232., w0(y3, 12), f, 0.], np.r_[14., 17., -206., w0(-90, 12), f, 0.], X0.ravel()])
            xs = np.r_[np.tile([2, 2, 2, .03, .03, .03, 40, .02], 4), np.ones(3 * len(NOMS)) * 4]
            s = least_squares(res, q, x_scale=xs, max_nfev=400)
            print(y3, f, "cout %.1f" % s.cost, [s.x[8 * i:8 * i + 3].round(1).tolist() + [round(s.x[8 * i + 6])] for i in range(4)])
            if best is None or s.cost < best.cost: best = s
    p = best.x; J = best.jac; sd = np.sqrt(np.maximum(np.diag(np.linalg.pinv(J.T @ J)), 0)); D = res(p, det=True)
    for i, n in enumerate(CAM): print(n, "C", p[8 * i:8 * i + 3].round(2), "f %.0f k1 %.3f" % (p[8 * i + 6], p[8 * i + 7]), "+/-", sd[8 * i:8 * i + 3].round(2))
    X = p[32:].reshape(-1, 3); sx = sd[32:].reshape(-1, 3)
    for i, n in enumerate(NOMS): print("%-18s %s +/- %s | %s" % (n, X[i].round(2), sx[i].round(2), D[n]))
    print({k: v for k, v in D.items() if k[0] == "M" and " " in k})
    json.dump({n: camera(p[8 * i:8 * i + 8]).tolist() for i, n in enumerate(CAM)} | {"X": {n: X[i].tolist() for i, n in enumerate(NOMS)}, "sd": {n: sx[i].tolist() for i, n in enumerate(NOMS)}}, open(K.W + "mr_cam.json", "w"), indent=0)
