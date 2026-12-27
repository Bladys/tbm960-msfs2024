# -*- coding: utf-8 -*-
"""Calage rapide de la forme : Gauss-Newton amorti, derivee du contour = deplacement du point de peau le long de la normale de la silhouette."""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from forme_volant import *
import forme_volant as FV
NTf, NAf = 84, 36; FV.TT = np.r_[np.linspace(0, TF - 1, 70), TF - np.cos(np.linspace(0, np.pi / 2, NTf - 70 + 1))[1:] * 1.0]; FV.TH = np.linspace(0, 2 * np.pi, NAf, endpoint=False)
SG = dict(D=.45, E=.55, A=.45, N=.5); pH = FV.pH2
def contours_N():
    from contours_N import EXT_, INT_, BAS_, BAG_; from affine import resample; L = []
    for P in (EXT_, INT_): q = resample(P, 6); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; L.append(np.c_[q, t[:, 1], -t[:, 0]])
    return np.concatenate(L)
CT["N-1"] = contours_N()
def silh_i(M, im, k):
    """segments de silhouette : indices des deux sommets dans le maillage double, points 2D, normale sortante"""
    A_, B_, n_ = [], [], []; qs = []
    nt, na = M.shape[:2]
    for h, sx in enumerate((1, -1)):
        X = en_H(M * [sx, 1, 1], im, k).reshape(M.shape); q = pH(im, X.reshape(-1, 3)).reshape(nt, na, 2); qs.append(q.reshape(-1, 2)); a, b = X[:-1], X[1:]; a2, b2 = np.roll(a, -1, 1), np.roll(b, -1, 1); nn = np.cross(b2 - a, a2 - b); g = np.sign((nn * (CAMS[im] - (a + b2) / 2)).sum(-1)); I = np.arange(nt * na).reshape(nt, na) + h * nt * na
        i, j = np.nonzero(g != np.roll(g, 1, 1)); ia, ib, c1, c2 = I[i, j], I[i + 1, j], I[i, (j + 1) % na], I[i, j - 1]
        i2, j2 = np.nonzero(g[1:] != g[:-1]); ja, jb, d1, d2 = I[i2 + 1, j2], I[i2 + 1, (j2 + 1) % na], I[i2, j2], I[np.minimum(i2 + 2, nt - 1), j2]
        A_.append(np.r_[ia, ja]); B_.append(np.r_[ib, jb]); n_.append(np.c_[np.r_[c1, d1], np.r_[c2, d2]])
    Q = np.concatenate(qs); A, B, C = np.concatenate(A_), np.concatenate(B_), np.concatenate(n_); t = Q[B] - Q[A]; L = np.linalg.norm(t, axis=1); ok = L > .3; A, B, C, t, L = A[ok], B[ok], C[ok], t[ok], L[ok]; n = np.c_[t[:, 1], -t[:, 0]] / L[:, None]; m = (Q[A] + Q[B]) / 2; sg = np.sign(((m - Q[C].mean(1)) * n).sum(1)); sg[sg == 0] = 1; return Q, A, B, n * sg[:, None]
CEN = {(im, k): CT['%s%+d' % (im, k)][:, :2].mean(0) for im, k in VUES}
def nui(x, v): return x[8 * K:].reshape(-1, 3)[v] if len(x) > 8 * K else np.zeros(3)
def apparie(M, x=np.zeros(0)):
    out = {}
    for v, (im, k) in enumerate(VUES):
        O_ = CT["%s%+d" % (im, k)]; no = O_[:, 2:4]; g = nui(x, v); q = CEN[im, k] + (O_[:, :2] - CEN[im, k]) * (1 + g[2] * .01) + g[:2]; Q, A, B, n = silh_i(M, im, k); a, t = Q[A], Q[B] - Q[A]; w = q[:, None] - a[None]; u = np.clip((w * t[None]).sum(-1) / (t ** 2).sum(1)[None], 0, 1); d = w - u[..., None] * t[None]; dist = np.linalg.norm(d, axis=-1); cs = np.abs(no @ n.T); j = (dist + 25 * (1 - cs)).argmin(1); i = np.arange(len(q)); out[im, k] = dict(A=A[j], B=B[j], u=u[i, j], n=n[j], r=(d[i, j] * n[j]).sum(1))
    return out
def lineaire(x, eps=1e-4, w=None):
    C, R, ex = dem(x); M = FV.surf(C, R, ex); ap = apparie(M, x); P = 8 * K; dM = np.empty((P,) + M.shape)
    h = np.r_[np.full(3 * K, 1e-3), np.full(5 * K, 1e-4)]
    for p in range(P): y = x.copy(); y[p] += h[p]; dM[p] = (FV.surf(*dem(y)) - M) / h[p]
    p0 = FV.plats(M) / .5; Jpl = np.zeros((len(p0), len(x)))
    for p in range(P): Jpl[:, p] = (FV.plats(M + dM[p] * .05) / .5 - p0) / .05
    dM = dM.reshape(P, -1, 3); N_ = M.shape[0] * M.shape[1]; J, r = [], []
    for v, ((im, k), a) in enumerate(ap.items()):
        sa = np.where(a["A"] < N_, 1, -1); ia, ib = a["A"] % N_, a["B"] % N_; m = M.reshape(-1, 3); p3 = ((1 - a["u"])[:, None] * m[ia] + a["u"][:, None] * m[ib]) * np.c_[sa, np.ones_like(sa), np.ones_like(sa)]
        q0 = pH(im, en_H(p3, im, k)); G = np.stack([(pH(im, en_H(p3 + .01 * np.eye(3)[c], im, k)) - q0) / .01 for c in range(3)], -1)   # (nq, 2, 3)
        g = np.einsum("qi,qic->qc", a["n"], G); g[:, 0] *= sa; d = (1 - a["u"])[None, :, None] * dM[:, ia] + a["u"][None, :, None] * dM[:, ib]; Jq = -np.einsum("pqc,qc->qp", d, g); s = PXMM[im] * SG[im]; Jn = np.zeros((len(Jq), len(x) - P))
        if Jn.shape[1]: Jn[:, 3 * v:3 * v + 2] = a['n']; Jn[:, 3 * v + 2] = ((CT['%s%+d' % (im, k)][:, :2] - CEN[im, k]) * a['n']).sum(1) * .01
        J.append(np.c_[Jq, Jn] / s); r.append(a["r"] / s)
    return p0, Jpl, np.concatenate(J), np.concatenate(r)
ESP = np.linalg.norm(np.diff(C0, axis=0), axis=1); D0 = np.gradient(C0, axis=0); D0 /= np.linalg.norm(D0, axis=1)[:, None]
def prior(x):
    C, R, ex = dem(x); d2 = np.diff(C, 2, axis=0) - np.diff(C0, 2, axis=0); lr = np.log(R); dc = C - C0; al = (dc * D0).sum(1); no = dc - al[:, None] * D0; S = lambda v, s: np.ravel(v) / s
    return np.concatenate([S(d2, PRI["c"]), S(np.diff(lr, 2, axis=0), PRI["r"]), S((lr[:, 0] - lr[:, 1])[:11], PRI["ei"]), S((lr[1:10, 2] - lr[1:10, 3]), .08), S(ex - 2.25, .2), S(np.diff(ex), .15), S(al, PRI["al"]), S(no, 30), S(lr - np.log(R0), .5), [(lr[0, 0] - lr[0, 1]) / .02], S(np.linalg.norm(np.diff(C, axis=0), axis=1) - ESP, PRI['esp']), S(x[8 * K:].reshape(-1, 3) / PRI['nui'], 1.)])
PRI = dict(c=3., r=.07, ei=.06, al=2., esp=1.5, nui=np.array([1.5, 1.5, .12]))
def cout(x, c=3.): 
    ap = apparie(FV.surf(*dem(x)), x); r = np.concatenate([a["r"] / PXMM[im] / SG[im] for (im, k), a in ap.items()]); return .5 * c * c * np.log1p((r / c) ** 2).sum() + .5 * (prior(x) ** 2).sum() + .5 * ((FV.plats(FV.surf(*dem(x))) / .5) ** 2).sum(), r
def bilan(x):
    e = {k: a["r"] / PXMM[k[0]] for k, a in apparie(FV.surf(*dem(x)), x).items()}; return " ".join("%s%+d %.2f/%.2f" % (k[0], k[1], np.sqrt((v ** 2).mean()), np.median(np.abs(v))) for k, v in e.items())
def cale(x, n=25, c=3.):
    lam = 1e-1; f, _ = cout(x, c); t0 = time.time()
    for it in range(n):
        pp, Jpl, J, r = lineaire(x); w = 1 / (1 + (r / c) ** 2); p0 = prior(x); Jp = np.stack([(prior(x + h * e) - p0) / h for h, e in zip(np.r_[np.full(3 * K, 1e-2), np.full(5 * K, 1e-3), np.full(len(x) - 8 * K, 1e-2)], np.eye(len(x)))], 1); H = (J * w[:, None]).T @ J + Jp.T @ Jp + Jpl.T @ Jpl; g = (J * w[:, None]).T @ r + Jp.T @ p0 + Jpl.T @ pp
        for _ in range(8):
            dx = -np.linalg.solve(H + lam * np.diag(np.diag(H)) + 1e-6 * np.eye(len(H)), g); dx[:3 * K] = np.clip(dx[:3 * K], -6, 6); dx[3 * K:8 * K] = np.clip(dx[3 * K:8 * K], -.15, .15); dx[8 * K:] = np.clip(dx[8 * K:], -2, 2); f2, _ = cout(x + dx, c)
            if f2 < f: x = x + dx; lam = max(lam / 3, 1e-5); ok = f - f2; f = f2; break
            lam *= 4; ok = 0
        if it % 4 == 0 or ok < 1e-2 * 5: print("it %2d cout %.1f lam %.0e  mm rms/mediane : %s  %.0f s" % (it, f, lam, bilan(x), time.time() - t0), flush=True)
        if ok < .05: break
    return x
if __name__ == "__main__":
    x = np.zeros(8 * K + 21); PRI.update(c=1.5, r=.04, al=.7); x = cale(x, 12, 10.); PRI.update(c=3., r=.07, al=2.); x = cale(x, 16, 5.); PRI.update(c=4., r=.09, al=3.); x = cale(x, 20, 3.); C, R, ex = dem(x)
    print("corrections d'image (px, px, %)", {"%s%+d" % v: nui(x, i).round(2).tolist() for i, v in enumerate(VUES)})
    json.dump(dict(T=T0.tolist(), C=C.tolist(), R=R.tolist(), N=N0.tolist(), ex=ex.tolist(), x=x.tolist()), open(V + "travail/forme_volant.json", "w"))
    for i in range(K): print("t %4.1f centre %s rayons ext/int/pil/nez %s expo %.2f" % (T0[i], C[i].round(1), R[i].round(1), ex[i]))
    print("platines (ecart, pentes)", FV.plats(FV.surf(C, R, ex)).round(2))
