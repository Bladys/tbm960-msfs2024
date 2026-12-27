# -*- coding: utf-8 -*-
"""Relief des trois pneus du groupe GB2/3, à appeler depuis patine_gb23.RELIEF_N(F) : hauteurs en pouces (négatives : creux).
Pavés légers de la bande de roulement, stries concentriques des flancs. La géométrie porte déjà les deux gorges circonférentielles.
    from relief_pneus import relief_pneus
    def RELIEF_N(F): return relief_pneus(F.P, F.est("gb_pneu"))"""
import numpy as np

MM = 1 / 25.4
ROUES = (((263.0, 148.0, -263.0), 1, 148.0, 44, (6.6, 10.6, 25.0), (124.5, 128.0, 131.5)), ((-263.0, 148.0, -263.0), -1, 148.0, 44, (6.6, 10.6, 25.0), (124.5, 128.0, 131.5)), ((0.0, 98.0, 531.0), 0, 98.0, 32, (6.4, 10.0, 25.0), (77.5, 80.5)))      # centre (x, h, a), côté, rayon, pavés par tour, bord du pavé central, bords des pavés latéraux, stries
PROF, LARG, INCL = 1.1, 2.6, 22.0                                                 # profondeur et largeur des entailles (mm), biais (degrés)


def _pas(d, b): return np.clip(.5 - d / b, 0, 1)                                 # 1 à l'intérieur (d < 0), bord adouci sur b


def relief_pneus(P, m, bord=.9):
    """P : (..., 3) positions en pouces (x gauche, h haut, a avant) ; m : masque des pixels de pneu"""
    h = np.zeros(P.shape[:-1], np.float32)
    if not m.any(): return h
    q = P[m].astype(float) / MM; v = np.zeros(len(q))
    for (x, y, a), s, R, n, (z0, z1, z2), S in ROUES:
        r = np.hypot(q[:, 1] - y, q[:, 2] - a); z = (q[:, 0] - x) * (s or 1); k = (r < R + 3) & (np.abs(z) < 36)
        if not k.any(): continue
        r, z, w = r[k], z[k], np.arctan2(q[k, 1] - y, q[k, 2] - a) * R; p = 2 * np.pi * R / n; t = np.tan(np.radians(INCL)); c = lambda u: np.abs((u / p) % 1 - .5) * p
        toit = _pas(R - 7.5 - r, 3.0); mil = _pas(np.abs(z) - z0, 1.0); lat = _pas(z1 - np.abs(z), 1.0) * _pas(np.abs(z) - z2, 2.0)
        e = mil * _pas(c(w + z * t) - LARG / 2, bord) + lat * _pas(c(w - np.abs(z) * t + p / 2) - LARG / 2, bord); f = -PROF * toit * np.clip(e, 0, 1)
        for u in S: f = f + .45 * np.exp(-((r - u) / .8) ** 2) * (np.abs(z) > 15)
        v[k] = f
    h[m] = v * MM; return h
