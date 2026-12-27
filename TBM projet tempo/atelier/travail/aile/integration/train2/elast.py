# flexible de frein : forme d'equilibre d'un tuyau de longueur constante (flexion minimale), pince au collier du fut et au collier P, libre dans l'anneau ; comparee aux photos b et e
import ch, sys, numpy as np
from scipy.optimize import minimize
import mouv_aile_jambe as MV, cotes_aile as G
import phe, cal_b2 as CB, rast as R
BASE, H0, B0 = MV.BASE, MV.H0, MV.B0; HE = float(G.ESSIEU[1] - G.Y_BAS_FUT); u_ = MV._u; UX = np.array([1.0, 0, 0])
PB = np.array([(931.7, 326.7), (935.8, 340), (944.2, 353.3), (955, 363.3), (966.7, 371.7), (983.3, 385.8), (995, 394.2), (1005, 405), (1011.7, 416.7), (1015.5, 428.3), (1016.2, 440), (1013.8, 451.7), (1007.5, 461.7), (996.7, 467.8), (985, 472.5), (976.7, 479.2), (972.5, 486.7), (970, 495)])      # axe du flexible sur la photo b
PE = np.array([(446.0, 397.0), (448.5, 407), (449.3, 425), (449.6, 440), (449.6, 455), (452, 470), (447.5, 483.3), (440, 492.5), (433, 490.5), (430.8, 485), (428.8, 477.5), (428.7, 472.5)])      # photo e : du fut jusque derriere le pied du compas
PE2 = np.array([(420.4, 488.3), (415, 504.2), (406.7, 523.3), (400.8, 530), (399.2, 534.2)])      # photo e : de sous le levier au collier P
RE = MV.R_GUIDE[0] - .20 - .10
def repere_anneau(v):
    z = np.array([0, G.COURSE_AMORTI * v, 0]); S = G._coude(H0, B0 + z, G.L_COMPAS, (0, 0, 1)); s = u_(S - H0); w = np.cross(UX, s); w = w if w[2] > 0 or w[1] > 0 else -w
    return H0 + MV.GUIDE[0] * UX + MV.GUIDE[1] * s + MV.GUIDE[2] * w, u_(MV.AXE_GUIDE[0] * UX + MV.AXE_GUIDE[1] * s + MV.AXE_GUIDE[2] * w), S, s, w
def bouts(v): return MV.DEPART, u_(MV.T_DEPART), MV.PINCE + np.array([0, G.COURSE_AMORTI * v, 0]), u_(MV.T_PINCE)
def _hermite(P, Tp, Q, Tq, n=60):
    t = np.linspace(0, 1, n)[:, None]; return (2 * t ** 3 - 3 * t ** 2 + 1) * P + (t ** 3 - 2 * t ** 2 + t) * Tp + (-2 * t ** 3 + 3 * t ** 2) * Q + (t ** 3 - t ** 2) * Tq
def cyl(P, A, t, r, lo, hi, raide):
    """repousse les noeuds hors d'un cylindre plein d'axe (A, t), rayon r, entre lo et hi le long de l'axe ; energie et gradient"""
    q = P - A; s = q @ t; rad = q - s[:, None] * t; d = np.linalg.norm(rad, axis=1); k = (s > lo) & (s < hi) & (d < r) & (d > 1e-6); e = np.where(k, r - d, 0); return raide * (e ** 2).sum(), -2 * raide * (e / np.maximum(d, 1e-6))[:, None] * rad
def energie(X, v, L, n, obst, g=0.0, KL=400.0, KA=60.0, KC=30.0):
    A, ta, C, tc = bouts(v); l = L / n; P = np.vstack([A, A + ta * l, X.reshape(-1, 3), C - tc * l, C]); GR = np.zeros_like(P)
    d2 = P[2:] - 2 * P[1:-1] + P[:-2]; E = (d2 ** 2).sum() / l ** 3; w = 2 * d2 / l ** 3; GR[2:] += w; GR[1:-1] -= 2 * w; GR[:-2] += w
    e = P[1:] - P[:-1]; m = np.linalg.norm(e, axis=1); q = m - l; E += KL * (q ** 2).sum() / l; f = (2 * KL * q / l / m)[:, None] * e; GR[1:] += f; GR[:-1] -= f
    O, t, S, s, w_ = repere_anneau(v); z = (P - O) @ t; rad = P - O - z[:, None] * t; d = np.linalg.norm(rad, axis=1); W = np.exp(-(z / .32) ** 4); W[:3] = 0; W[-3:] = 0; ex = np.maximum(d - RE, 0) * (d < 3)
    E += KA * (W * ex ** 2).sum(); GR += (2 * KA * W * ex / np.maximum(d, 1e-6))[:, None] * rad; GR += (KA * ex ** 2 * W * (-4 * (z / .32) ** 3 / .32))[:, None] * t
    if obst:
        for c in obst(v, S, s, w_): a, b = cyl(P, *c, KC); E += a; GR += b
    if g: E += g * l * P[:, 1].sum(); GR[:, 1] += g * l
    return E, GR[2:-2].ravel()
def obstacles(v, S, s, w):
    z = np.array([0, G.COURSE_AMORTI * v, 0]); r = .21; HY = np.array([0, 1.0, 0]); DU, DS = -.26, -.16
    return [(np.zeros(3), HY, 1.36 + r, -12, 0), (np.zeros(3), HY, 2.26 + r, 0, 9), (np.array([0, HE, 0]) + z, HY, 2.18 + r, 9.9, 12.9), (H0 + UX * DU, UX, .64 + r, -2.1, 2.3), (H0 + UX * (DU + 0), UX, .40 + r, 1.9, 3.0), (B0 + z + UX * DU, UX, .64 + r, -2.1, 2.05), (B0 + z, UX, .42 + r, 1.8, 3.05), (S + UX * DS, UX, .60 + r, -1, 1.5)]
def depart(v, L, n, cote=(1.0, 0, .3)):
    """courbe de depart : passe dans l'anneau puis fait un ventre du cote voulu"""
    A, ta, C, tc = bouts(v); O, t, *_ = repere_anneau(v); a = _hermite(A, ta * np.linalg.norm(O - A), O, t * np.linalg.norm(O - A), 30); M = (O + C) / 2; c = u_(np.array(cote, float))
    def b(k): s = np.linspace(0, 1, 60)[:, None]; return O + (C - O) * s + k * c * np.sin(np.pi * s)
    lo, hi = 0, 6
    for _ in range(40):
        k = (lo + hi) / 2; Q = np.vstack([a, b(k)[1:]])
        if MV._lg(Q) > L: hi = k
        else: lo = k
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; x = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(x, s, Q[:, i]) for i in range(3)], 1)
def resous(v, L, n=56, cote=(1.0, 0, .3), P0=None, obst=obstacles, g=0.0, it=6000):
    P = depart(v, L, n, cote) if P0 is None else P0; r = minimize(energie, P[2:-2].ravel(), args=(v, L, n, obst, g), jac=True, method="L-BFGS-B", options=dict(maxiter=it, maxfun=it * 2, maxcor=30, ftol=1e-13, gtol=1e-7)); A, ta, C, tc = bouts(v); l = L / n
    return np.vstack([A, A + ta * l, r.x.reshape(-1, 3), C - tc * l, C]), r.fun
def rayon_min(P): d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); k = np.linalg.norm(np.diff(d / l[:, None], axis=0), axis=1) / (.5 * (l[1:] + l[:-1])); return 1 / k.max()
_s = CB.fit(3500); CAMB = CB.cam(_s.x, 3500); AMB = float(_s.x[6])
def pix_b(P): return R.proj(CAMB, np.asarray(P, float) + BASE)
def ecart(px, C):
    """distance des points releves a la ligne projetee C"""
    a, b = C[:-1], C[1:]; e = b - a; t = np.clip(((px[:, None] - a) * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-9), 0, 1); return np.linalg.norm(px[:, None] - a - t[..., None] * e, axis=2).min(1)
if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True, linewidth=200); print("photo b amorti %.3f, photo e %.3f" % (AMB, phe.AM)); z = pix_b(BASE * 0 + H0)[1]; print("echelle b %.1f px/in" % (3500 / z), "echelle e %.1f px/in" % (phe.CAM[6] / phe.pix(H0[None])[1][0]))
    for v in (0, .3, AMB, phe.AM, 1): O, t, *_ = repere_anneau(v); A, ta, C, tc = bouts(v); print("v %.2f anneau" % v, O, t, "collier", C, "corde fut-anneau %.2f anneau-collier %.2f" % (np.linalg.norm(O - A), np.linalg.norm(C - O)))
    P = MV.courbe(AMB); print("actuel : ecart photo b", ecart(PB, pix_b(P)[0]).round(1), "photo e", ecart(PE, phe.pix(MV.courbe(phe.AM))[0]).round(1), ecart(PE2, phe.pix(MV.courbe(phe.AM))[0]).round(1))
    for L in [float(q) for q in sys.argv[1:]] or [9, 9.5, 10, 10.5, 11, 11.5, 12]:
        for cote in ((1.0, 0, .3), (.6, 0, 1.0)):
            a, ea = resous(AMB, L, cote=cote); b, eb = resous(phe.AM, L, cote=cote); xb = ecart(PB, pix_b(a)[0]); xe, xf = ecart(PE, phe.pix(b)[0]), ecart(PE2, phe.pix(b)[0])
            print("L %.1f cote %s E %.2f %.2f rayon %.2f %.2f | b moyen %.1f max %.1f px | e boucle %.1f max %.1f, bas %.1f max %.1f px | b u max %.2f d max %.2f ; e u max %.2f d max %.2f h min %.2f" % (L, cote, ea, eb, rayon_min(a), rayon_min(b), xb.mean(), xb.max(), xe.mean(), xe.max(), xf.mean(), xf.max(), a[:, 0].max(), a[:, 2].max(), b[:, 0].max(), b[:, 2].max(), b[:, 1].min()), flush=True)
