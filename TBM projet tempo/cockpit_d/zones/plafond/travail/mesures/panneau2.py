# -*- coding: utf-8 -*-
"""Calcul commun des trois vues : cameras, places (arc, s) des pieces, angle des leviers sur OFF. Leve le doute de sens (camera au-dessus ou au-dessous)."""
import sys, time, itertools, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
import panneau as Q
from panneau import *
X_, A_ = B._X, B._A
def S(a, s, n):
    """Points (vectorise) : arc, s, n en mm -> H."""
    a, s, n = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float), np.asarray(n, float)); x = np.interp(a, A_, X_); d = np.stack([np.ones_like(x), -2 * .00883 * x, -2 * .01798 * x], -1); d = d - (d @ B.v)[..., None] * B.v; d /= np.linalg.norm(d, axis=-1)[..., None]; N = np.cross(-d, B.v); P = np.stack([x, 30.209 - .00883 * x * x, -130.913 - .01798 * x * x], -1); return P + (B.v * s[..., None] + N * n[..., None]) / 25.4
K = ["2376", "2402", "2643"]; PT["2376"] += [(E, "SUP_001", (4, 155), 1.0), (M, "SUP_008 bord", (40, 268), 1.5)]
OBS = []                                                 # (vue, indice point, hauteur, pixel)
noms = []
for k in K:
    for z, n, p, h in PT[k]:
        if n.startswith(("bord", "platine")): continue
        if n not in noms: noms.append(n)
        OBS.append((K.index(k), noms.index(n), h, plein(z, p)))
OV, OI, OH, OP = (np.array([o[i] for o in OBS]) for i in range(4))
# bouts de leviers sur OFF : (vue, piece, agrandissement, pixel, longueur, pivot n)
LEV = [("2402", "SUP_014", T_, (181, 328), 18.5, 2.0), ("2402", "SUP_017", T_, (578, 352), 17.0, 1.0), ("2402", "SUP_020", T_, (1064, 329), 17.0, 1.0), ("2402", "SUP_021", Z, (463, 402), 19.0, 1.0), ("2643", "SUP_014", C, (878, 522), 18.5, 2.0), ("2643", "SUP_017", C, (1137, 566), 17.0, 1.0), ("2376", "SUP_014", M, (1040, 350), 18.5, 2.0)]
LV = np.array([K.index(l[0]) for l in LEV]); LI = np.array([noms.index(l[1]) if l[1] in noms else -1 for l in LEV]); LP = np.array([plein(l[2], l[3]) for l in LEV]); LL = np.array([l[4] for l in LEV]); LN = np.array([l[5] for l in LEV])
nc, nn = 7 * len(K), len(noms); HA, BA = S(AR, 59.4, 0), S(AR, 0.0, 0)
LG = [(K.index(k), NA.index(a) if a is not None else (-1 if s else -2), plein(z, p)) for k in K for z, a, s, p in LIG[k]]
def residus(v):
    ar = v[nc:nc + 7]; pt = v[nc + 7:nc + 7 + 2 * nn].reshape(-1, 2); th = np.radians(v[-1]); o = []; Pj = {}
    for i in range(len(K)):
        c = v[7 * i:7 * i + 7]; Pj[i] = (proj(c, HA), proj(c, BA), proj(c, S(ar, 6.0, 0)), proj(c, S(ar, 54.0, 0))); m = OV == i; P = S(pt[OI[m], 0], pt[OI[m], 1], OH[m]); o.append(((proj(c, P) - OP[m]) / 1.5).ravel()); m = LV == i
        if m.any(): q = pt[LI[m]]; P = S(q[:, 0], q[:, 1] - LL[m] * np.sin(th), LN[m] + LL[m] * np.cos(th)); o.append(((proj(c, P) - LP[m]) / 2.0).ravel())
        o.append([(c[6] - .859) / .02])
    for i, j, z in LG:
        h, b, p, q = Pj[i]
        if j >= 0: o.append([dist((p[j], q[j]), z)])
        else: L = h if j == -1 else b; g = int(np.argmin(((L - z) ** 2).sum(1))); g = min(max(g, 1), len(L) - 2); o.append([dist((L[g - 1], L[g + 1]), z)])
    return np.concatenate([np.asarray(x, float).ravel() for x in o] + [(ar - np.array(NA)) / 1.5, [(v[-1] - 15.5) / 3.0]])
def seule(k, cote):
    """camera seule, depart du cote demande (+1 : camera du cote arriere du panneau, s grand)."""
    i = K.index(k); L = LIG[k]; KK = {a: S(np.array([a, a]), np.array([6.0, 54.0]), 0) for a in NA}
    def r(c):
        h, b = proj(c, HA), proj(c, BA); o = [(c[6] - .859) / .02]
        for z, a, s, p in L:
            q = plein(z, p)
            if a is not None: o.append(dist(proj(c, KK[a]), q))
            else: W = h if s else b; j = int(np.argmin(((W - q) ** 2).sum(1))); j = min(max(j, 1), len(W) - 2); o.append(dist((W[j - 1], W[j + 1]), q))
        uv = (c[:3] - S(0.0, 30.0, 0)) @ B.v * 25.4; o.append(min(0.0, cote * uv) / 10); return np.array(o)
    best = None
    for dx in (7, 0, -5):
        for d in (8, 12): s = least_squares(r, depart(k, dx, d, -3.0 * cote), loss="soft_l1", f_scale=2.0, x_scale=np.r_[1, 1, 1, .1, .1, .1, .05], max_nfev=100); ok = (s.x[:3] - S(0.0, 30.0, 0)) @ B.n > 3; best = s if ok and (best is None or s.cost < best.cost) else best
    return best
if __name__ == "__main__":
    t0 = time.time(); D = {}
    for k in K:
        for q in (1, -1):
            s = seule(k, q)
            if s is not None: D[k, q] = s.x; print(k, "cote", q, "cout %.1f" % s.cost, "uvn", np.round(B.uv(s.x[:3])), "%.0f s" % (time.time() - t0), flush=True)
    best = None
    for co in itertools.product((1, -1), repeat=3):
        if any((k, q) not in D for k, q in zip(K, co)): continue
        cam = [D[k, q] for k, q in zip(K, co)]; p0 = np.zeros((nn, 2)); nb = np.zeros(nn)
        for v_, i_, h_, z_ in OBS: q = tole(cam[v_], z_, h_); p0[i_] += q; nb[i_] += 1
        v0 = np.r_[np.concatenate(cam), NA, (p0 / nb[:, None]).ravel(), 15.5]; s = least_squares(residus, v0, loss="soft_l1", f_scale=1.5, x_scale=np.r_[np.tile([1, 1, 1, .1, .1, .1, .05], 3), np.ones(7) * 2, np.ones(2 * nn) * 3, 3], max_nfev=25); print(co, "cout %.1f" % s.cost, "angle OFF %.1f" % s.x[-1], "%.0f s" % (time.time() - t0), flush=True)
        if best is None or s.cost < best[0]: best = (s.cost, s.x, co)
        np.save(ICI + "panneau2.npy", best[1])
        if time.time() - t0 > 700: break
    c, v, co = best; r = residus(v); print("retenu", co, "cout %.1f" % c, "limites", np.round(v[nc:nc + 7], 1), "angle OFF %.1f" % v[-1])
    for i, k in enumerate(K): print(k, "camera (u, v, n)", np.round(B.uv(v[7 * i:7 * i + 3])), "f %.3f" % v[7 * i + 6])
    for n, q in zip(noms, v[nc + 7:nc + 7 + 2 * nn].reshape(-1, 2)): print("  %-18s %7.1f %6.1f" % (n, *q))
