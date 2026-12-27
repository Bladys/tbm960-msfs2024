# -*- coding: utf-8 -*-
"""Cherche des cles de sortie sans contact : penalite sur le champ de distance (cabine a tablette relevee), depart = cles actuelles jusqu'a .40, arrivee = pose posee."""
import sys, time, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D)
import chemin as C, pose_finale as PF, mouv_fus_vitrage as M, cotes_fuselage as F
GEO = "cabine_geo_int.npz"; C.Z = np.load(D + GEO); E = C.champ(C.FIXES, "champ_int.npy")
R1 = M.pose(None, dict(issue=1.0)); P0 = np.linalg.inv(R1["ISSUE"]); Q = []
for g, P in C.mobiles(.7).items(): L = P0 @ R1[g]; Q.append(P @ L[:3, :3].T + L[:3, 3])
P = np.concatenate(Q); _, i = np.unique(np.round(P / .55), axis=0, return_index=True); P = P[i]; print("points", len(P))
X = np.array([1.0, 0, 0]); O = np.array([0, 6.4, -182.9]); Yv = np.array([0, 1.0, 0])


def panneau(x, y, a, lacet, bascule, assiette):
    return M.glisse(np.array([x, y, a])) @ F.matrice(O, O + X, assiette) @ F.matrice(M.COIN, M.COIN + Yv, lacet) @ F.matrice(M.PIVOT, M.PIVOT + M.AXE, -bascule)


def jeu(k):
    T = panneau(*k); q = P @ T[:3, :3].T + T[:3, 3]; return C.dist(E, q), q


BASE = np.array([(0.0, 0.0, .92, 0.0, 0.0, 15.0, 0), (.14, .295, 1.741, -.27, -7.9, 15.5, 0), (.28, -.346, 1.714, -1.15, -9.5, 16.2, 0), (.40, -.334, 1.60, -2.63, -12.8, 16.8, 0), (.52, 1.439, 1.735, -4.55, -16.7, 18.1, 0)])


def montre(K, n=41, tit=""):
    for s in np.linspace(0, 1, n):
        k = M.cles(K, s); d, q = jeu(k); i = int(d.argmin()); print("  %.3f  jeu %.2f en (%5.1f %5.1f %6.1f)  x %5.2f y %5.2f a %5.2f lacet %6.1f bascule %5.1f assiette %4.1f  haut %.1f" % (s, d[i], *q[i], *k, q[:, 1].max()))


if __name__ == "__main__":
    fin = [float(v) for v in sys.argv[1].split(",")]                         # x,y,a,lacet,bascule,assiette
    d, q = jeu(fin); print("fin : jeu %.2f" % d.min())
    rng = np.random.default_rng(3); n0 = int(sys.argv[2]) if len(sys.argv) > 2 else 4; N = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    A = BASE[:n0].copy(); t0 = float(sys.argv[4]) if len(sys.argv) > 4 else .30; A[:, 0] *= t0 / A[-1, 0]
    u = np.linspace(0, 1, N + 2)[1:-1]; B0 = A[-1, 1:] + (np.array(fin) - A[-1, 1:]) * u[:, None]; ts = t0 + (1 - t0) * u; S = np.r_[np.linspace(t0, 1, 30)[1:-1]]; MA = .45
    ech = np.array([1.5, 1.5, 1.5, 6, 8, 3.0])

    def cle(B): return np.r_[A, np.c_[ts, B], [[1.0] + fin]]

    def cout(B):
        K = cle(B); c = 0; pr = None
        for s in S:
            k = M.cles(K, s); d, q = jeu(k); m = np.clip(MA - d, 0, None); c += 40 * m.max() ** 2 + .002 * (m ** 2).sum()
        v = np.diff(K[:, 1:] / ech, axis=0) / np.diff(K[:, 0])[:, None]; return c + .0015 * (np.diff(v, axis=0) ** 2).sum()

    best = B0; cb = cout(best); sg = 1.0; t = time.time(); print("depart", round(cb, 3))
    while time.time() - t < float(sys.argv[5] if len(sys.argv) > 5 else 60):
        j = rng.integers(0, N, 1) if rng.random() < .6 else np.arange(N); B = best.copy(); B[j] += rng.normal(size=(len(j), 6)) * ech * .35 * sg * (rng.random(6) < .6); c = cout(B)
        if c < cb: best, cb = B, c; sg = min(sg * 1.25, 2)
        else: sg = max(sg * .985, .04)
    K = cle(best); print("cout %.4f" % cb); print(np.array2string(K, precision=3, suppress_small=True, separator=", ")); montre(K)
    np.save(D + (sys.argv[6] if len(sys.argv) > 6 else "cles1.npy"), K)
