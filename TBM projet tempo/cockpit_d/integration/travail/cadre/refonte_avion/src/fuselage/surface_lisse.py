# -*- coding: utf-8 -*-
"""Surface de reference du fuselage, sans ses defauts de reflet : memes formes que surface_fuselage.py (S).

S garde quatre defauts qui se voient peu en position mais qui cassent les reflets d'une peinture brillante (mesures du 25/12/2026, refonte/peaux_vitrages) :
  1. le raccord au capot (raccord.npz), releve sur une section a facettes : dents de 0,1 a 0,2 mm tous les 5 degres, du capot jusqu'a a -97, et pente differente de celle du capot de 0,5 a 1,2 degre ;
  2. une marche de 0,1 a 2,8 mm a theta = 125 degres, de a -104 a a -156 : la grille de la verriere s'arrete la, juste au-dessus du joint bas, et la section du fuselage reprend sans raccord.
     C'est elle qui faisait le pli et le petit cran a l'avant des karmans (leur bord traverse cette ligne a a -128) ;
  3. le pied du pare-brise (S._pied) : cassures de pente au bout de la couture (63, 68 et 73 degres) ;
  4. la fin de la grille de la verriere a a -156.
Ici ces zones viennent de peau_lisse.npz, calcule par ajuster_peau_lisse.py. Les contours des portes, du coffre, des hublots et des glaces y gardent leur surface (ecart moyen de quelques centiemes de millimetre).

  rayon, point, normale : memes arguments que dans S.   ecart(th, a) = rayon lisse moins rayon de S, en pouces.
Emploi : `normale` pour les normales de toute tole exterieure ; `point` pour les toles qui ne touchent pas une piece posee sur S (peaux, karmans)."""
import os
import numpy as np
import surface_fuselage as S

PI = np.pi; _Z = None; FIN = (-171.0, -180.0)                                     # derriere, S reprend seule


def _grille():
    global _Z
    if _Z is None: z = np.load(os.path.join(S.ICI, "peau_lisse.npz")); _Z = {k: z[k] for k in z.files}
    return _Z


def _lit(T, A, U, t, a):
    """interpolation par B-spline cubique (courbure continue) ; symetrie en theta = 0 et 180."""
    n, m = U.shape; u = np.clip((t - T[0]) / (T[1] - T[0]), 0, n - 1.0001); v = np.clip((a - A[0]) / (A[1] - A[0]), 0, m - 1.0001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
    ki = [np.abs(i + d) for d in (-1, 0, 1, 2)]; ki = [np.where(k > n - 1, 2 * (n - 1) - k, k) for k in ki]; b = lambda t: ((1 - t) ** 3 / 6, (3 * t ** 3 - 6 * t * t + 4) / 6, (-3 * t ** 3 + 3 * t * t + 3 * t + 1) / 6, t ** 3 / 6)
    r = 0.0
    for p, x in zip(b(u), ki):
        for q, d in zip(b(v), (-1, 0, 1, 2)):
            y = j + d; g = np.where(y < 0, 2 * U[x, 0] - U[x, 1], np.where(y > m - 1, 2 * U[x, m - 1] - U[x, m - 2], U[x, np.clip(y, 0, m - 1)])); r = r + p * q * g
    return r


def rayon(th, a):
    """rayon de la section, comme S.rayon ; valable aussi devant le joint du capot, jusqu'a a -68 (section du capot)."""
    z = _grille(); th, a = np.broadcast_arrays(np.abs(np.asarray(th, float)), np.asarray(a, float)); th = np.where(th > PI, 2 * PI - th, th); f = np.clip((a - FIN[1]) / (FIN[0] - FIN[1]), 0, 1); f = f * f * f * (10 - 15 * f + 6 * f * f); r = np.empty(th.shape); q = f < 1
    if q.any(): r[q] = S.rayon(th[q], a[q])
    ac = np.where(th <= z["tip"], S.a_couture(th), S.a_couture(z["tip"])); nez = (a > ac) & (f > 0); ver = ~nez & (f > 0)      # sous le bout de la couture les deux feuilles sont confondues
    if nez.any(): r[nez] = _lit(z["T"], z["A1"], z["U1"], th[nez], a[nez])
    if ver.any(): v = _lit(z["T"], z["A2"], z["U2"], th[ver], a[ver]); r[ver] = np.where(f[ver] >= 1, v, v * f[ver] + np.where(f[ver] < 1, np.nan_to_num(r[ver]), 0) * (1 - f[ver]))
    return r


def theta_y(y, a, cote=1):
    """comme S.theta_y, sur la surface lisse."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = np.abs(S.theta_y(y, a, 1))
    for _ in range(5): f = lambda t: S.YC(a) + rayon(t, a) * np.cos(t); v = f(t); d = (f(t + 1e-3) - f(t - 1e-3)) / 2e-3; t = np.clip(t - np.clip((v - y) / np.where(np.abs(d) > 1e-3, d, -1e9), -.02, .02), 1e-4, PI - 1e-4)
    return cote * t


def theta_x(x, a, dessous=False):
    """comme S.theta_x, sur la surface lisse."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); t = np.abs(S.theta_x(np.abs(x), a, dessous))
    for _ in range(5): f = lambda t: rayon(t, a) * np.sin(t); v = f(t); d = (f(t + 1e-3) - f(t - 1e-3)) / 2e-3; t = np.clip(t - np.clip((v - np.abs(x)) / np.where(np.abs(d) > 1e-3, d, 1e9), -.02, .02), 0, PI)
    return np.where(x < 0, -1, 1) * t


def _normale_mixte(th, a, e, da):
    """normale lisse devant a -180, normale de S derriere (exactement celle d'avant : d'autres pieces s'y appuient)."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); q = a < FIN[1] - .13
    if q.all(): return S.normale(th, a)
    N = normale(th, a, e, da)
    if q.any(): N[q] = S.normale(th[q], a[q])
    return N


class Peau:
    """remplace le module surface_fuselage pour une piece posee sur la peau maillee : memes noms, surface lisse ; le reste (YC, pchip, lisse, a_couture...) vient de S."""
    def __getattr__(self, n): return getattr(S, n)
    rayon = staticmethod(lambda th, a, brut=False: rayon(th, a)); point = staticmethod(lambda th, a, d=0.0: point(th, a, d)); normale = staticmethod(lambda th, a, e=4e-3, da=.12: _normale_mixte(th, a, e, da)); theta_y = staticmethod(theta_y); theta_x = staticmethod(theta_x); flanc = staticmethod(lambda y, a, cote=1, d=0.0: point(theta_y(y, a, cote), a, d))


def ecart(th, a): return rayon(th, a) - S.rayon(np.abs(np.asarray(th, float)), a)


def point(th, a, d=0.0):
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); r = rayon(th, a); P = np.stack([r * np.sin(th), S.YC(a) + r * np.cos(th), a], -1); return P if np.ndim(d) == 0 and d == 0 else P + np.asarray(d)[..., None] * normale(th, a)


def normale(th, a, e=4e-3, da=.12, cote=None):
    """normale unitaire sortante. cote : pour un point pose sur la couture du pare-brise, 1 = normale du nez, -1 = normale de la verriere (derivee prise d'un seul cote)."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); q = lambda t, b: (lambda r: np.stack([r * np.sin(t), S.YC(b) + r * np.cos(t), b], -1))(rayon(t, b))
    if cote is not None: a = np.where(cote > 0, np.maximum(a, S.a_couture(th) + 1.3 * da + .02), np.minimum(a, np.where(np.abs(th) <= _grille()["tip"], S.a_couture(th), 1e9) - 1.3 * da - .02))
    U = q(th + e, a) - q(th - e, a); V = q(th, a + da) - q(th, a - da); n = np.cross(V, U); n = n / np.linalg.norm(n, axis=-1, keepdims=True); s = np.stack([np.sin(th), np.cos(th), np.zeros_like(th)], -1); return np.where((n * s).sum(-1, keepdims=True) < 0, -n, n)
