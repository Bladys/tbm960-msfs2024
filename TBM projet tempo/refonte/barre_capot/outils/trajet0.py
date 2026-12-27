# -*- coding: utf-8 -*-
"""Recherche du chemin de sortie du crochet : la tige monte dans son trou, puis avance vers le nez et sort de la bouche. Tout en pouces, porte ouverte."""
import sys, os, math
sys.dont_write_bytecode = True
S = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion", "src")); sys.path.insert(0, S)
import numpy as np, pieces_capot as P
from formes import coude, norme, longueur
np.set_printoptions(precision=3, suppress=True)
V = lambda x, y, s: np.array([x, y, -3.85 - s]); c = 1
PIED, FOND, BOUT = V(20.487, 10.25, 65.129), V(20.68, 10.185, 66.24), V(20.64, 9.29, 66.22); RC, RAYON = .14, [.36, .17]
A, B = V(20.65, 10.60, 65.67), V(21.15, 10.45, 70.9); t = norme(B - A); RI, RE = .545, .605
S_T, Y_T, PROF = 64.5, -1.10, 1.42; S_A, Y_A, H_A = 46.8, -2.49, 1.25; COURSE = 4.60
l0 = P.abscisse(S_T, y=Y_T); q = P.pt(S_T, l0, c, PROF); o = P.tourne_porte(q, c, 86.0); L = np.linalg.norm(PIED - o); u = (PIED - o) / L
d0 = norme(P.pt(S_A, P.abscisse(S_A, y=Y_A), c, H_A) - q); w = P.tourne_porte(np.array([q, q + d0]), c, 86.0); d0o = norme(w[1] - w[0]); ax = norme(np.cross(u, d0o)); ang = math.degrees(math.acos(u @ d0o))
print("pivot ouvert (%.2f, %.2f, s %.2f)  L %.3f  u %s  rangee (porte ouverte) %s  angle %.2f" % (o[0], o[1], -3.85 - o[2], L, u, d0o, ang))
axe = coude([PIED - u * .75, PIED, FOND, BOUT], RAYON, 9); T = np.gradient(axe, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
# surface de la tige : anneaux de 24 points, bout chanfreine de .05
from formes import au_long
D = longueur(axe)[-1]; pts = []
for d in np.arange(0, D + .001, .04):
    p, tg = au_long(axe, min(d, D - 1e-4)); r = RC if d < D - .06 else RC - (d - (D - .06)) * .9; x = norme(np.cross(tg, (.3, .2, .9))); y = np.cross(tg, x); a = np.linspace(0, 2 * np.pi, 24, endpoint=False); pts.append(p + r * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y))
Z = np.concatenate(pts); trou_p, trou_d = FOND, norme(BOUT - FOND)


def rot(X, deg):
    r = math.radians(deg); X = X - o; return o + X * math.cos(r) + np.cross(ax, X) * math.sin(r) + np.outer(X @ ax, ax) * (1 - math.cos(r))


def pose(X, th, e): return rot(X - u * e, th)      # th : degres depuis la position accrochee, vers le rangement ; e : pouces de retrait


def pen(X, RT=.165):
    """penetration (positive) ou jeu (negatif) entre des points et la paroi du tube, trou deduit."""
    a = (X - A) @ t; rho = np.linalg.norm(X - A - a[:, None] * t, axis=1); g = np.linalg.norm((X - trou_p) - ((X - trou_p) @ trou_d)[:, None] * trou_d, axis=1); bas = ((X - trou_p) @ trou_d) > -.1
    dedans = np.minimum(np.minimum(rho - RI, RE - rho), a); dehors = -np.hypot(np.maximum(np.maximum(RI - rho, rho - RE), 0), np.maximum(-a, 0)); p = np.where(dedans > 0, dedans, dehors)
    return np.where(bas & (g < .6), np.minimum(p, g - RT), p)      # dans l'axe du trou : la distance au bord du trou


p0 = pen(Z); i0 = int(np.argmax(p0)); print("accrochee : penetration %.3f en" % p0.max(), Z[i0] * [1, 1, -1] - [0, 0, 3.85])
def chemin(a1, e1, dl, b, n=25, dit=False):
    S_ = np.linspace(0, 1, n); m1 = [pen(pose(Z, a1 * s, e1 * s)).max() for s in S_]; m2 = [pen(pose(Z, a1 + (dl - a1) * s, e1 + b * s)).max() for s in S_]; i, j = int(np.argmax(m1)), int(np.argmax(m2))
    a = ((pose(Z, dl, e1 + b) - A) @ t).max()
    if dit: print("  montee : penetration max %.4f a %.2f ; sortie : max %.4f a %.2f ; reste %.2f in devant la bouche" % (m1[i], S_[i], m2[j], S_[j], -a))
    return max(m1[i], m2[j]), a


best = (9,)
for a1 in np.arange(-.45, .11, .05):
    for e1 in np.arange(.74, .86, .01):
        for dl in (2.6,):
            for b in np.arange(.0, .40, .03):
                m, a = chemin(a1, e1, dl, b)
                if m < best[0]: best = (m, a1, e1, dl, b, a)
print("meilleur : penetration %.4f, montee %.2f in avec %.2f deg, sortie jusqu'a %.2f deg et %.2f in de plus ; bout a %.2f in de la bouche" % (best[0], best[2], best[1], best[3], best[4], best[5])); chemin(*best[1:5], dit=True)
