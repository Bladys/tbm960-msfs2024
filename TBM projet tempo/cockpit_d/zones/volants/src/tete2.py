# -*- coding: utf-8 -*-
"""Suite de tete.py : champ final de la tete (hauteur H cote pilote, cuvette), puis grille (t, angle) relachee sur la surface. Ecrit travail/champ_tete.npz et travail/peau_base.npz"""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from tete import *
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def sdf(O): return (distance_transform_edt(~O) - distance_transform_edt(O)) * PAS + np.where(O, .5, -.5) * PAS
def hauteur(P, T, A):
    """H(u, v) du dessus cote pilote : sieges des platines, col, bourrelet, vallee du pouce, bord de la cuvette"""
    def siege(nom, r):
        c, n, _ = PL[nom]; a = unit(np.cross([0, 1, 0], n)); b = np.cross(n, a); return uvh(np.array([c + k * r * (np.cos(t) * a + np.sin(t) * b) - .3 * n for k in (0, .55, 1.) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)]))
    q = uvh(P); m = (T > 8.4) & (T < 9.9) & (A > 18) & (A < 162); S = q[m]; S = S[::max(1, len(S) // 260)]
    ctl = np.array([(-14.8, -15.1, 3.4), (-10.4, -26.9, 9.0), (-2.7, -36.2, 19.0), (6.1, -42, 27), (-18, 0, 3.2), (-13, 13, 2.8), (0, 19, 2.9), (13, 13, 4.4), (18.5, 2, 7.0), (24.5, -4, 12.5), (0, -18.5, 1.6), (2.5, -27, 6.6), (7, -35.5, 16.5), (12, -24, 10.5), (16.5, -12.5, 9.5), (8, -18, 4.0), (-7, -20, 2.6)], float)
    Sd, Sc = siege("disc", 12.0), siege("cws", 10.5); X = np.r_[S, Sd, Sc, ctl]; sm = np.r_[np.full(len(S), 3.), np.full(len(Sd) + len(Sc), .15), np.full(len(ctl), 5.)]; return RBFInterpolator(X[:, :2], X[:, 2], kernel="thin_plate_spline", smoothing=sm)
def champ(cuv=True):
    z = np.load(V + "travail/occ.npz"); O = np.unpackbits(z["O"])[:np.prod(z["forme"])].reshape(z["forme"]).astype(bool); P0 = FV.surf(C, R, ex, td, ad); Ad, Td = np.meshgrid(np.degrees(ad), td); H = hauteur(P0, Td, Ad)
    G = np.stack(np.meshgrid(gu, gv, indexing="ij"), -1).reshape(-1, 2); Hg = H(G).reshape(len(gu), len(gv)); dHu, dHv = np.gradient(Hg, PAS); pen = np.sqrt(1 + dHu ** 2 + dHv ** 2)
    ft = gaussian_filter(sdf(O), 1.3); E = np.maximum.accumulate(O, 2); fe = gaussian_filter(sdf(E), 1.6); fh = (gh[None, None] - Hg[..., None]) / np.minimum(pen, 2.2)[..., None]; f = smax(fe, fh, 11.0); s = sst((gv + 57) / 14)[None, :, None]; f = ft * (1 - s) + f * s; f = gaussian_filter(f, 2.6)
    return (creuse(f) if cuv else f.astype(np.float32)), Hg
def creuse(f):
    U, V_ = np.meshgrid(gu, gv, indexing="ij"); r = np.hypot(U, V_)[..., None]; h = gh[None, None]; d = smax((r - (15.5 + .55 * np.maximum(h + 1, 0))) * .88, -1.0 - h, .9); f = smax(f, -d, 4.2); f = gaussian_filter(f, .55); return f.astype(np.float32)
class Surface:
    def __init__(s, f): s.f = f; s.g = np.stack(np.gradient(f, PAS), 0).astype(np.float32)
    def val(s, P):
        q = uvh(P); ijk = np.stack([(q[..., 0] - U0) / PAS, (q[..., 1] - V0_) / PAS, (q[..., 2] - H0) / PAS]); sh = ijk.shape[1:]; ijk = ijk.reshape(3, -1); v = map_coordinates(s.f, ijk, order=1, mode="nearest").reshape(sh); g = np.stack([map_coordinates(s.g[c], ijk, order=1, mode="nearest").reshape(sh) for c in range(3)], -1); return v, g[..., 0:1] * e1 + g[..., 1:2] * e2 + g[..., 2:3] * n0
    def proj(s, P, n=3, pas=3.0):
        for _ in range(n): v, g = s.val(P); L2 = np.maximum((g ** 2).sum(-1), .05); d = -(v / L2)[..., None] * g; l = np.linalg.norm(d, axis=-1, keepdims=True); P = P + d * np.minimum(1, pas / np.maximum(l, 1e-9))
        return P
def relache(P, S, w, n=60, k=.5, tours=2):
    """glisse la grille sur la surface pour l'etaler ; w : poids par ligne (0 = fixe)"""
    w = w[:, None, None]
    for i in range(n):
        T = P.copy(); T[1:-1] = (P[2:] + P[:-2]) / 2; L = (np.roll(P, 1, 1) + np.roll(P, -1, 1)) / 2; Q = P + w * k * (.5 * (L + T) - P); Q[-1] = Q[-2].mean(0); P = P + w * (S.proj(Q, 1) - P)
    return P + np.minimum(w * 5, 1) * (S.proj(P, tours) - P)
if __name__ == "__main__":
    t0 = time.time(); f, Hg = champ(); np.savez_compressed(V + "travail/champ_tete.npz", f=f, Hg=Hg); S = Surface(f); print("champ %.1f s" % (time.time() - t0), flush=True)
    # grille grossiere d'abord (etale vite), puis dense
    tg = np.r_[np.linspace(0, 9.6, 97), np.linspace(9.6, 14, 45)[1:], 15 - np.cos(np.linspace(0, np.pi / 2, 12))[1:]]; ag = np.linspace(0, 2 * np.pi, 96, endpoint=False); P = FV.surf(C, R, ex, tg, ag); w = sst((tg - 9.55) / .5); P = relache(P, S, w, 260); np.savez(V + "travail/grille_tete.npz", P=P, tg=tg, ag=ag)
    from scipy.interpolate import RegularGridInterpolator
    Q = np.concatenate([P[:, -3:], P, P[:, :4]], 1); a = np.r_[ag[-3:] - 2 * np.pi, ag, ag[:4] + 2 * np.pi]; k = np.arange(len(tg), dtype=float); ki = np.interp(td, tg, k); I = RegularGridInterpolator((k, a), Q, method="cubic"); D = np.stack(np.meshgrid(ki, ad, indexing="ij"), -1).reshape(-1, 2); Pd = I(D).reshape(len(td), len(ad), 3); base_ = FV.surf(C, R, ex, td, ad); wd = sst((td - 9.55) / .5)[:, None, None]; Pd = np.where(td[:, None, None] <= 9.55, base_, Pd); Pd = Pd + np.minimum(wd * 5, 1) * (S.proj(Pd, 4) - Pd); N = normales(Pd)
    v, g = S.val(Pd); gn = g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-6); N = np.where(td[:, None, None] > 10.0, gn, N); np.savez_compressed(V + "travail/peau_base.npz", P=Pd.astype(np.float32), N=N.astype(np.float32), td=td, ad=ad); print("fini %.1f s ; ecart au champ, max %.2f mm" % (time.time() - t0, np.abs(v[td > 10.2]).max()))
