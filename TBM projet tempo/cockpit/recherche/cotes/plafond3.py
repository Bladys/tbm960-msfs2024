# -*- coding: utf-8 -*-
"""Panneau superieur, surface reprise avec un etalon officiel : la plaquette ARTEX ELT (vis 26,4 x 43,9 mm) et les voyants ronds"""
import plafond as P0
from plafond import *
def inter(V, crop, u, v, h=0.):
    im, p = lu(crop, u, v); c = CAMS[im]; o = H(c[:3])[0]; d = H(c[:3] + rayon(c, [p])[0])[0] - o; n = np.array([-np.cos(V[4]), -np.sin(V[4])])
    # resolution directe : point sur le rayon tel que y,a soient sur la surface decalee
    x, s, k = o[0] + 20 * d[0], 1.2, 23.
    for _ in range(12):
        e = o + k * d; x = e[0]; b = np.array([V[0] - V[2] * x * x + h * n[0], V[1] - V[3] * x * x + h * n[1]]); dy, da = e[1] - b[0], e[2] - b[1]
        s = dy * np.sin(V[4]) - da * np.cos(V[4]); q = dy * np.cos(V[4]) + da * np.sin(V[4])     # q : ecart hors de la surface
        k -= q / (d[1] * np.cos(V[4]) + d[2] * np.sin(V[4]) + 2 * x * d[0] * (V[2] * np.cos(V[4]) + V[3] * np.sin(V[4])))
    return x, s, surf(V, x, s)
HV = .17   # tete de vis au-dessus de la tole, en pouces
VIS = [(1115, 135), (1326, 139), (1036, 461), (1228, 466)]
RONDS = [("n1", (182, 246, 265, 324), .05), ("n2", (158, 115, 236, 200), .05)]
def etalon(v):
    p = [inter(v, "n3", *q, HV)[2] for q in VIS]; L = lambda i, j: 25.4 * np.linalg.norm(p[i] - p[j]); return np.array([L(0, 1), L(2, 3), L(0, 2), L(1, 3)])
def rond(v):
    o = []
    for c, b, h in RONDS:
        g, d, t, f = (inter(v, c, *q, h) for q in ((b[0], (b[1] + b[3]) / 2), (b[2], (b[1] + b[3]) / 2), ((b[0] + b[2]) / 2, b[1]), ((b[0] + b[2]) / 2, b[3]))); o.append(np.linalg.norm(t[2] - f[2]) / np.linalg.norm(g[2] - d[2]))
    return np.array(o)
def res2(v, w1=1., w2=1.): return np.r_[res(v), w1 * (etalon(v) - [26.4, 26.4, 43.9, 43.9]) / .4, w2 * (rond(v) - 1) / .03]
if __name__ == "__main__":
    for nom, w1, w2 in (("sans etalon", 0, 0), ("etalon ELT seul", 1, 0), ("ELT + ronds", 1, 1)):
        k = least_squares(lambda v: res2(v, w1, w2), V); v = k.x; print("%-16s yb %.3f ab %.3f ky %.5f ka %.5f pente %.1f ; s sep haut %.3f bord haut %.3f bas %.3f ; cout total %.1f (bords et libres %.1f / %d)" % (nom, *v[:4], np.degrees(v[4]), *v[5:8], k.cost, .5 * (res(v) ** 2).sum(), len(res(v)))); print("   vis ELT (mm)", etalon(v).round(1), " ronds", rond(v).round(3))
        r = res(v).reshape(-1, 2) * [.12, .2]; nn = len(sb), len(sh), len(BH), len(BB), len(lib); i = 0
        for t, m in zip(("sep bas", "sep haut", "bord haut DxF", "bord bas DxF", "libres"), nn): print("     %-14s ecart moyen y %+.3f a %+.3f  rms y %.3f a %.3f" % (t, *r[i:i + m].mean(0), *np.sqrt((r[i:i + m] ** 2).mean(0)))); i += m
