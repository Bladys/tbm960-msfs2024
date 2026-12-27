# -*- coding: utf-8 -*-
"""Retopologie du demi-volant : une grille de quadrangles (bras + poignee : 40 colonnes ; tete : deux panneaux 20 colonnes, coque pilote et coque nez, cousus sur la ligne de joint). La grille haute est la meme, subdivisee, avec les details.
Ecrit travail/peau.npz : A_bas, H_bas (deux panneaux), A_haut, H_haut, finitions."""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from corrige import *
from scipy.interpolate import interp1d, make_interp_spline
from scipy.ndimage import zoom
NC, NR = 40, 20                                            # colonnes du tube, rangs de la tete
RT = np.array([0, .42, .85, 1.28, 1.7, 2.1, 2.48, 2.85, 3.2, 3.5, 3.78, 4.05, 4.4, 4.75, 5.08, 5.4, 5.72, 6.06, 6.45, 6.9, 7.4, 7.92, 8.45, 8.97, 9.55])      # rangs du bras et de la poignee (parametre t)
I_CUIR, I_BAG, I_COQ = 11, 23, 24
TE, TI = 358.0, 199.0                                      # angles de la ligne de joint au ras de la bague
def angles(t):
    """angle (degres) de chaque colonne au rang t : regulier sur la poignee, cale sur la ligne de joint a la bague"""
    u = 360 * np.arange(NC + 1) / NC; w = np.r_[TE - 360 + (TI - TE + 360) * np.arange(21) / 20, TI + (TE - TI) * np.arange(1, 21) / 20]; k = sst((np.asarray(t) - 7.6) / 1.9); return u * (1 - k) + w * k
def ligne(pts, S, n, bouts=None):
    """courbe lisse par des points, ramenee sur la surface, n + 1 points a pas egal"""
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; from scipy.interpolate import UnivariateSpline
    f = [UnivariateSpline(s, p[:, c], k=3, s=len(p) * .8, w=np.r_[8, np.ones(len(p) - 2), 8]) for c in range(3)]; q = np.stack([g(np.linspace(0, s[-1], 400)) for g in f], 1)
    for _ in range(3): q[1:-1] = S.proj(q[1:-1], 2); q[1:-1] = (q[:-2] + q[1:-1] * 2 + q[2:]) / 4
    q[1:] = S.proj(q[1:], 3); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, s[-1], n + 1), s, q[:, c]) for c in range(3)], 1), s[-1]
def coons(b, h, g, d):
    """surface de depart entre quatre bords (bas, haut, gauche, droite)"""
    n, m = len(g) - 1, len(b) - 1; v = np.linspace(0, 1, n + 1)[:, None, None]; u = np.linspace(0, 1, m + 1)[None, :, None]; return (1 - v) * b[None] + v * h[None] + (1 - u) * g[:, None] + u * d[:, None] - ((1 - u) * (1 - v) * b[0] + u * (1 - v) * b[-1] + (1 - u) * v * h[0] + u * v * h[-1])
def etale(P, S, fixe, n, k=.6, p=1.3):
    """glisse la grille sur la surface ; p > 0 : les zones de longues mailles tirent plus fort (longueurs lissees), les cotes s'egalisent"""
    li = lambda A: gaussian_filter(A, 1.6, mode="nearest") ** p
    for i in range(n):
        if p and i % 5 == 0 or i == 0: wv = li(np.linalg.norm(np.diff(P, axis=0), axis=-1))[..., None] if p else np.ones((P.shape[0] - 1, P.shape[1], 1)); wh = li(np.linalg.norm(np.diff(P, axis=1), axis=-1))[..., None] if p else np.ones((P.shape[0], P.shape[1] - 1, 1))
        a, b, c, d = wv[1:, 1:-1], wv[:-1, 1:-1], wh[1:-1, 1:], wh[1:-1, :-1]; Q = P.copy(); Q[1:-1, 1:-1] = (a * P[2:, 1:-1] + b * P[:-2, 1:-1] + c * P[1:-1, 2:] + d * P[1:-1, :-2]) / (a + b + c + d); Q = P + k * (Q - P); Q = S.proj(Q, 1, 1.5); P = np.where(fixe[..., None], P, Q)
    return P
def pose_anneaux(P, S, i0, j0, rayons):
    """ancre des anneaux carres de la grille sur des cercles autour du centre de la cuvette"""
    fx = np.zeros(P.shape[:2], bool); X = P.copy(); X[i0, j0] = S.proj((c0 - n0)[None], 3)[0]; fx[i0, j0] = True
    for m, r in rayons.items():
        for di in range(-m, m + 1):
            for dj in range(-m, m + 1):
                if max(abs(di), abs(dj)) != m or (m == 5 and (di > 2 or dj > 3)): continue
                if abs(di) == m: a = np.arctan2(di, 0) ; ang = np.pi / 2 * np.sign(di) - np.sign(di) * (-dj / m) * np.pi / 4       # cote haut ou bas
                else: ang = (0 if dj < 0 else np.pi) + (di / m) * np.pi / 4 * (1 if dj < 0 else -1)
                h = 25.; p = c0 + r * (np.cos(ang) * e1 + np.sin(ang) * e2); z = np.linspace(-6, 24, 121); q = p + z[:, None] * n0; v, _ = S.val(q); k = np.nonzero(v > 0)[0]; k = k[0] if len(k) else 60; X[i0 + di, j0 + dj] = S.proj((p + z[k] * n0)[None], 3)[0]; fx[i0 + di, j0 + dj] = True
    return X, fx
def sur(P, k1, k2, S=None):
    """subdivise une grille (cubique), ramene sur la surface si S"""
    m, n = P.shape[:2]; a, b = np.linspace(0, m - 1, (m - 1) * k1 + 1), np.linspace(0, n - 1, (n - 1) * k2 + 1); Q = make_interp_spline(np.arange(m), P, k=3, axis=0)(a); Q = make_interp_spline(np.arange(n), Q, k=3, axis=1)(b); return Q if S is None else S.proj(Q, 4)
def normg(P, ref=None):
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); return n
if __name__ == "__main__":
    t0 = time.time(); z = np.load(V + "travail/champ_tete.npz"); S = Surface(z["f"].astype(float)); b = np.load(V + "travail/peau_base.npz"); D = b["P"].astype(float)
    A = np.stack([ech(D, np.full(NC + 1, t), angles(t)) for t in RT]); A[0, :, 0] = 0
    A[-1] = S.proj(A[-1], 3); jE = touche(S, *JOINT[1])[::-1]; jI = touche(S, *JOINT[-1])[::-1]; print("joint ext", jE.round(1).tolist()); print("joint int", jI.round(1).tolist()); jE, jI = (q[~np.isnan(q).any(1)] for q in (jE, jI))
    ext = np.vstack([A[-1, 0], jE[2:12]]); inte = np.vstack([A[-1, 20], jI[2:13]]); haut = np.vstack([jE[11], jE[12:], [(117, 127.5, 44), (106, 129, 42)], jI[12:][::-1]]); gE, lE = ligne(ext, S, NR); gI, lI = ligne(inte, S, NR); haut[0], haut[-1] = gE[-1], gI[-1]; gH, lH = ligne(haut, S, 20); gH[0], gH[-1] = gE[-1], gI[-1]; print("ligne de joint : exterieur %.0f, interieur %.0f, dessus %.0f mm" % (lE, lI, lH))
    pil = coons(A[-1, :21], gH, gE, gI); nez = coons(A[-1, 20:][::-1], gH, gE, gI)          # nez : colonne 0 = exterieur aussi
    pil[1:-1, 1:-1] += 12 * n0; nez[1:-1, 1:-1] -= 25 * n0; bord = np.zeros(pil.shape[:2], bool); bord[[0, -1]] = True; bord[:, [0, -1]] = True; pil = np.where(bord[..., None], pil, S.proj(pil, 25, 4)); nez = np.where(bord[..., None], nez, S.proj(nez, 25, 4)); pil = etale(pil, S, bord, 500, .6, 0); pil = etale(pil, S, bord, 500, .5); nez = etale(nez, S, bord, 900, .6, 0); nez = etale(nez, S, bord, 1200, .5); nez = np.where(bord[..., None], nez, S.proj(nez, 6))
    q = uvh(pil); d = np.hypot(q[..., 0], q[..., 1]) + 3 * np.maximum(0, 6 - q[..., 2] * 0 - 6); i0, j0 = np.unravel_index(d.argmin(), d.shape); i0, j0 = NR - 5, 12; print("rangs", np.round(d.min(1), 1)); print("centre de la cuvette au rang", i0, "colonne", j0, "sur", pil.shape)
    X, fx = pose_anneaux(pil, S, i0, j0, {3: 14.9, 4: 18.6}); pil = etale(X, S, bord | fx, 700, .5, 1.0); pil = np.where((bord)[..., None], pil, S.proj(pil, 6)); v, _ = S.val(pil); v2, _ = S.val(nez); print("ecart a la surface", np.abs(v).max().round(3), np.abs(v2).max().round(3), "%.0f s" % (time.time() - t0)); L = lambda P: (np.linalg.norm(np.diff(P, axis=0), axis=2), np.linalg.norm(np.diff(P, axis=1), axis=2))
    for nom, P in (("bras+poignee", A), ("coque pilote", pil), ("coque nez", nez)): a, c = L(P); print(nom, P.shape, "cotes mm : rangs %.1f a %.1f, colonnes %.1f a %.1f" % (a.min(), a.max(), c.min(), c.max()))
    np.savez_compressed(V + "travail/grille_bas.npz", A=A, pil=pil, nez=nez, i0=i0, j0=j0); print("triangles par demi-volant", 2 * ((len(RT) - 1) * NC + 2 * NR * 20))
