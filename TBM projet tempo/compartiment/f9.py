import sys, time, json, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]
import numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix, csr_matrix
from scipy.spatial.transform import Rotation as Rot
import video_pts as V, f4
from f4 import an_av, an_ar, ar_bas, SOUR, ecart, LI, A
from faisceau import regarde
IMS = ["874", "876", "877", "873", "865", "906", "854", "846", "934"]; NC = 10; NOM = list(V.COM); np.set_printoptions(precision=2, suppress=True, linewidth=180)
def pj(q, X, im):
    Xc = Rot.from_rotvec(q[:3]).as_matrix() @ (np.asarray(X, float) - q[3:6]).T; f = np.exp(q[6]) * V.EV[im] / V.E2; z = np.maximum(Xc[2], 1.0); x, y = Xc[0] / z, Xc[1] / z; r = 1 + q[7] * (x * x + y * y); return np.stack([V.CX[im] + q[8] + f * x * r, V.CY[im] + q[9] + f * y * r], 1)
def blocs(st, q, im):
    R = {}
    if im in V.AR: R["ar"] = ecart(V.AR[im], pj(q, an_ar(st[0]), im))
    if im in V.AVT: R["av"] = ecart(V.AVT[im], pj(q, an_av(st[1]), im))
    ba = ar_bas(st[2], st[3], st[0])
    if im in V.BAS: R["bas"] = ecart(V.BAS[im], pj(q, ba, im))
    if im in V.SOU: R["soute"] = ecart(V.SOU[im], pj(q, SOUR, im))
    if im in ("846", "934"): R["coin"] = pj(q, ar_bas(st[2], st[3], st[0])[-1:] * 0 + coin_ar(st), im) - V.COIN[im]
    if im == "874": R["coin"] = pj(q, coin_av(st), im) - V.COIN[im]
    return R
TR = f4.TRI
def sur(y, s):
    d = [np.interp(y, m[:, 1], m[:, 0]) for m in TR]; return np.array([[np.interp(s, f4.SB, d), y, A(s)]])
def coin_ar(st): return sur(st[3], st[0])
def coin_av(st): return sur(st[2], st[1])
W = dict(ar=.6, av=.6, bas=1.0, soute=.5, coin=2.0)
STP = np.array([69.85, 32.2, -5.70, -6.73]); SST = np.array([.12, .25, .08, .05])
def vecteur(p, ims, detail=False):
    st = p[:4]; X = p[4 + NC * len(ims):].reshape(-1, 3); out = {}
    for i, im in enumerate(ims):
        q = p[4 + NC * i:4 + NC * (i + 1)]
        for n, v in blocs(st, q, im).items(): out[im, n] = v
        L = [j for j, n in enumerate(NOM) if im in V.COM[n]]; out[im, "pts"] = pj(q, X[L], im) - np.array([V.COM[NOM[j]][im] for j in L])
    return out
def fun(p, ims, f0, lie, sk, sc):
    R = vecteur(p, ims); a = [v.ravel() * W.get(k[1], 1.0) for k, v in R.items()]; Q = p[4:4 + NC * len(ims)].reshape(-1, NC); m = Q[:, 6].mean()
    return np.r_[np.concatenate(a), (p[:4] - STP) / SST, (Q[:, 6] - m) / lie, (m - np.log(f0)) / .15, (Q[:, 7] - Q[:, 7].mean()) / .02, Q[:, 7].mean() / sk, Q[:, 8:].ravel() / sc]
def creuse(p, ims, *a):
    r0 = fun(p, ims, *a); J = lil_matrix((len(r0), len(p)), dtype=np.int8); R = vecteur(p, ims); r = 0
    for (im, n), v in R.items():
        i = ims.index(im); k = v.size; J[r:r + k, 4 + NC * i:4 + NC * (i + 1)] = 1
        if n == "pts":
            for t, j in enumerate([j for j, m in enumerate(NOM) if im in V.COM[m]]): J[r + 2 * t:r + 2 * t + 2, 4 + NC * len(ims) + 3 * j:4 + NC * len(ims) + 3 * j + 3] = 1
        elif n != "soute": J[r:r + k, :4] = 1
        r += k
    J[r:, :4 + NC * len(ims)] = 1; return csr_matrix(J)
def groupes(S):
    """colonnes regroupables (aucune ligne commune) -> differences finies peu nombreuses."""
    from scipy.optimize._numdiff import group_columns
    return group_columns(S)
def bil(R, X=None):
    par = {}
    for (im, n), v in R.items(): e = np.linalg.norm(v.reshape(-1, 2), axis=1); par.setdefault(n, []).append("%s %.1f/%.1f" % (im, np.sqrt((e ** 2).mean()), e.max()))
    for n, l in par.items(): print("   %-8s" % n, "  ".join(l))
def triangule(ims, Q, j):
    A_, b_ = [], []
    for i, im in enumerate(ims):
        if im in V.COM[NOM[j]]:
            q = Q[i]; u = V.COM[NOM[j]][im]; f = np.exp(q[6]) * V.EV[im] / V.E2; d = Rot.from_rotvec(q[:3]).as_matrix().T @ np.array([(u[0] - V.CX[im] - q[8]) / f, (u[1] - V.CY[im] - q[9]) / f, 1.0]); d /= np.linalg.norm(d); M = np.eye(3) - np.outer(d, d); A_.append(M); b_.append(M @ q[3:6])
    return np.linalg.solve(sum(A_) + 1e-6 * np.eye(3), sum(b_))
if __name__ == "__main__":
    d = np.load(os.path.join(D, "k3_1300.npy")); f0 = 1350.0; dep = {"934": d[4:14], "846": d[14:24], "854": d[24:34]}
    # departs des autres images : a vue, puis pose seule sur les courbes et les points deja triangules
    P1 = ["934", "846", "854"]; Q1 = [dep[i] for i in P1]; X = {}
    for j, n in enumerate(NOM):
        if sum(im in V.COM[n] for im in P1) >= 2: X[j] = triangule(P1, Q1, j)
    st = np.array([70.0, 32.1, -5.70, -6.73])
    G0 = {"874": ((60, 6, -80), (18, 3, -54)), "876": ((58, 5, -84), (20, 2, -56)), "877": ((48, 6, -84), (20, 2, -60)), "873": ((55, 12, -70), (16, 5, -54)), "865": ((50, 16, -58), (14, 7, -53)), "906": ((60, 7, -66), (18, 4, -44))}
    for im, (C, T) in G0.items():
        best = None
        for dx in (0, 12, -10):
            for da in (0, 10, -10):
                q0 = np.r_[regarde(np.array(C, float) + (dx, 0, da), np.array(T, float), f0), 0, 0, 0]; L = [j for j in X if im in V.COM[NOM[j]]]
                def g(q):
                    R = blocs(st, q, im); return np.r_[np.concatenate([v.ravel() * W.get(k, 1) for k, v in R.items()] + [np.zeros(0)]), (pj(q, np.array([X[j] for j in L]), im) - np.array([V.COM[NOM[j]][im] for j in L])).ravel() * .7, (q[6] - np.log(f0)) / .05, q[7] / .03, q[8:] / 8]
                s = least_squares(g, q0, loss="soft_l1", f_scale=2.0, max_nfev=80, x_scale=[.03, .03, .03, 3, 3, 3, .05, .03, 8, 8])
                if best is None or s.cost < best.cost: best = s
        dep[im] = best.x; print("depart", im, "cout %.0f" % best.cost, best.x[3:6], "f %.0f" % np.exp(best.x[6]), flush=True)
    Q = [dep[im] for im in IMS]; XX = np.array([triangule(IMS, Q, j) for j in range(len(NOM))]); p0 = np.r_[st, np.concatenate(Q), XX.ravel()]; a = (IMS, f0, .02, .05, 10.0)
    S = creuse(p0, *a); xs = np.r_[.2, .2, .1, .1, np.tile([.02, .02, .02, 2, 2, 2, .05, .03, 8, 8], len(IMS)), np.full(XX.size, 1.0)]; t = time.time()
    s = least_squares(fun, p0, args=a, loss="soft_l1", f_scale=2.0, max_nfev=60, x_scale=xs, jac_sparsity=S, tr_solver="lsmr"); p = s.x; print("cout %.0f nfev %d %.0f s" % (s.cost, s.nfev, time.time() - t)); np.save(os.path.join(D, "f9.npy"), p)
    print("structure sar %.2f sav %.2f y0 %.2f y1 %.2f" % tuple(p[:4]))
    for i, im in enumerate(IMS): q = p[4 + NC * i:4 + NC * (i + 1)]; print("  camera", im, q[3:6], "f %.0f k1 %.3f dc %.0f %.0f" % (np.exp(q[6]), *q[7:]))
    R = vecteur(p, IMS); bil(R); XX = p[4 + NC * len(IMS):].reshape(-1, 3)
    for j, n in enumerate(NOM):
        L = [im for im in IMS if im in V.COM[n]]; e = [np.linalg.norm(R[im, "pts"][[m for m in range(len(NOM)) if im in V.COM[NOM[m]]].index(j)]) for im in L]; print("   %-16s x %6.2f y %6.2f s %6.2f   ecarts px %s" % (n, XX[j, 0], XX[j, 1], -3.85 - XX[j, 2], " ".join("%s:%.0f" % (im, v) for im, v in zip(L, e))))
