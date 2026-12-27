# -*- coding: utf-8 -*-
"""sangles.py : ceintures posees sur le siege vide, boucle fermee sur l'assise. Tout dans S (mm). Le chemin des harnais est une corde tendue sur le dossier, un peu detendue ; les ventrales suivent l'assise."""
import math
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from noyau import *
import cuirs as C, siege as SG
from siege import Panneau

LARG, EP = 47.0, 1.3                                      # sangle de 47 mm, 1,3 mm d'epaisseur
_a, _d = C.assise(), C.dossier()


def _table(c, pose=None, i=(0, 2, 1), t1=1.0):
    t, q = np.meshgrid(np.linspace(0, c.L * t1, 260), np.linspace(-2.0, 2.0, 161), indexing="ij"); P = c.dessus(t, q).reshape(-1, 3); return LinearNDInterpolator(P[:, [i[0], i[1]]], P[:, i[2]])


_ya = _table(_a, t1=.52); _fd = _table(_d, i=(0, 1, 2), t1=.80)


def sol(X, Z):
    """Hauteur Y du dessus de l'assise."""
    return _ya(np.asarray(X, float), np.asarray(Z, float))


def sol_n(X, Z, e=1.5):
    gx = (sol(X + e, Z) - sol(X - e, Z)) / (2 * e); gz = (sol(X, Z + e) - sol(X, Z - e)) / (2 * e); return u(np.stack([-gx, np.ones_like(gx), -gz], -1))


def dos_f(X, h):
    return _fd(np.asarray(X, float), np.asarray(h, float))


BOUCLE = np.array([4.0, 0.0, 98.0])                       # centre de la boucle sur l'assise
BOUCLE[1] = float(sol(BOUCLE[0], BOUCLE[2])) + 9.0
BOUCLE_N = u(sol_n(np.array(BOUCLE[0]), np.array(BOUCLE[2])) * 1.0 + np.array([0, .0, .10]))
RAYON_SORTIE = 60.0                                       # du centre de la boucle au bout de la sangle
REGLAGE_H = 150.0                                         # hauteur des boucles de reglage des harnais sur le dossier


def lisse3(P, N, n=400):
    """Courbe lisse par des points et leurs normales."""
    c = Courbe(P); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = k / k[-1]; s = np.linspace(0, 1, n); M = u(np.stack([np.interp(s, k, N[:, i]) for i in range(3)], 1)); return c, (lambda t: u(np.stack([np.interp(np.asarray(t, float) / c.L, s, M[:, i]) for i in range(3)], -1)))


class Sangle:
    """Ruban de sangle : c(t) la fibre moyenne, n(t) la normale du cote visible."""

    def __init__(s, nom, P, N, larg=LARG, ep=EP, ondule=None):
        s.nom, s.larg = nom, larg; s.c, s.n = lisse3(np.asarray(P, float), np.asarray(N, float)); s.L = s.c.L; s.ondule = ondule; s.bout = 0.0
        s.ep = lambda t: ep + s.bout * lisse(np.asarray(t, float), s.L - 24, s.L - 9)      # bout replie autour de la barre de la languette

    def F(s, cote):
        def f(t, q):
            t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); p, T, n = s.c.P(t), s.c.T(t), s.n(t); b = u(np.cross(n, T)); n = np.cross(T, b); w = s.larg / 2 - .35 * (np.abs(q) > .985); r = p + b * (w * q)[..., None] + n * (cote * s.ep(t) / 2 * (1 - .55 * (np.abs(q) > .985)))[..., None]
            if s.ondule is not None: r = r + n * s.ondule(t, q)[..., None]
            return r
        return f

    def repere(s, t):
        """Point, tangente, normale, travers a l'abscisse t (pour les ferrures)."""
        p, T, n = s.c.P(t), s.c.T(t), s.n(t); b = u(np.cross(n, T)); return p, T, np.cross(T, b), b

    def panneaux(s, ts, qs=(-1, -.94, 0, .94, 1), densite=.85, dos=True):
        ts = np.asarray(ts, float); P = [Panneau(s.nom + "_face", s.F(1), ts, qs, "sangle", False, densite=densite, info=dict(s=s, ilot=getattr(s, "ilot", s.nom.split("_")[0]) + "_face"))]
        P.append(Panneau(s.nom + "_dos", s.F(-1), ts, qs, "sangle", True, densite=densite, info=dict(s=s, ilot=getattr(s, "ilot", s.nom.split("_")[0]) + "_face"))); f1, f2 = s.F(1), s.F(-1)
        for sg in (1, -1): P.append(Panneau(s.nom + "_chant%d" % (sg > 0), (lambda sg: lambda t, w: f1(t, np.full_like(np.asarray(t, float) + 0 * np.asarray(w, float), sg)) * (1 - np.asarray(w, float))[..., None] + f2(t, np.full_like(np.asarray(t, float) + 0 * np.asarray(w, float), sg)) * np.asarray(w, float)[..., None])(sg), ts, [0, 1], "cache", sg < 0, densite=.6, info=dict(s=s)))
        b = lambda t0: np.vstack([f1(np.full(len(qs), t0), np.array(qs)), f2(np.full(len(qs), t0), np.array(qs)[::-1])]); T0, T1 = s.c.T(ts[0]), s.c.T(ts[-1]); return P, [(s.nom + "_b0", b(ts[0]), -T0), (s.nom + "_b1", b(ts[-1]), T1)]


def _hull(Q):
    """Chaine tendue de Q[0] a Q[-1] du cote gauche du parcours."""
    h = [0]
    for i in range(1, len(Q)):
        while len(h) > 1:
            a, b = Q[h[-2]], Q[h[-1]]
            if (b[0] - a[0]) * (Q[i][1] - a[1]) - (b[1] - a[1]) * (Q[i][0] - a[0]) >= 0: h.pop()
            else: break
        h.append(i)
    return np.array(h)


def harnais(sg):
    """Harnais d'epaule sg = +1 (exterieur) ou -1 (allee) : sort de l'entaille, descend tendu sur le dossier, rejoint la boucle en biais."""
    x0 = 30.0 * sg; phi = math.radians(27) * sg; R = RAYON_SORTIE; h = np.linspace(566, 26, 220); X = x0 + 0 * h; f = dos_f(X, h) + EP / 2 + .6; A = C.pose_dossier(np.stack([X, h, f], 1)); fin = BOUCLE + np.array([R * math.sin(phi), 0, -R * math.cos(phi)]); z = np.linspace(8, fin[2], 40); w = np.linspace(0, 1, 40); xb = x0 * 1.06 * (1 - w) + fin[0] * w + 5.0 * sg * np.sin(np.pi * w); B = np.stack([xb, sol(xb, z) + EP / 2 + 1.2 + 8 * lisse(z, fin[2] - 30, fin[2]), z], 1); Q = np.vstack([A, B]); q = Q[:, [2, 1]]; k = _hull(q); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; T = np.stack([np.interp(s, s[k], q[k, 0]), np.interp(s, s[k], q[k, 1])], 1); lache = .40; M = q * lache + T * (1 - lache); xx = np.interp(s, [0, s[-1] * .55, s[219], s[-1]], [x0, x0, x0 * 1.06, fin[0]]); xx[220:] = xb; xx = np.convolve(np.pad(xx, 12, mode="edge"), np.ones(25) / 25, "valid"); P = np.stack([xx, M[:, 1], M[:, 0]], 1); P[-1] = [fin[0], M[-1, 1], fin[2]]
    n0 = 12; av = C.pose_dossier(np.stack([np.full(n0, x0), np.linspace(596, 570, n0), np.linspace(-2, float(f[0]) - .5, n0)], 1)); P = np.vstack([av[:-1], P]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; i = np.unique(np.searchsorted(s, np.r_[0, 14, 28, np.linspace(45, s[-1], 17)]).clip(0, len(s) - 1)); P = P[i]; T = u(np.gradient(P, axis=0)); N = u(np.cross(T, np.array([1.0, 0, 0]))); N *= np.sign(N[:, 1:].sum(1) + 1e-9)[:, None]; r = Sangle("harnais_%s" % ("e" if sg > 0 else "a"), P, N); r.bout = 4.4; return r


class Ventrale(Sangle):
    """Sangle ventrale : ruban DROIT dans le developpement du dessus et de l'arriere de l'assise. Elle passe donc l'arete arriere en biais comme une vraie sangle ; ses rangs tournent pour suivre l'arete, puis elle descend dans le creux."""
    XC, FIN = 165.0, -13.0                                  # croisement avec l'arete arriere (mm) ; profondeur du bout dans le creux

    def __init__(s, nom, sg):
        s.nom, s.sg, s.larg, s.ondule, s.bout, s.ilot = nom, sg, LARG, None, 4.4, nom; z0 = C.Z_ARR; o = EP / 2 + .45; arc = o * math.pi / 2; w = LARG / 2; E = np.array([RAYON_SORTIE * sg + BOUCLE[0], 90.0 - z0]); A = np.array([s.XC * sg, 0.0]); d = E - A; k = -d[0] / d[1]                 # pente dX/dv vers l'arriere
        v = np.r_[np.linspace(s.FIN, 0, 90)[:-1], np.linspace(0, E[1], 420)]; X = np.where(v < 0, A[0] + k * 11.0 * (1 - np.exp(np.minimum(v, 0) / 11.0)), A[0] - k * v); P = np.stack([X, v], 1); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = 460; tt = np.linspace(0, t[-1], n); X, v = np.interp(tt, t, X), np.interp(tt, t, v); T = np.stack([np.gradient(X, tt), np.gradient(v, tt)], 1); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([T[:, 1], -T[:, 0]], 1); sig = T[:, 0] / T[:, 1] * lisse(v, 58, 14); q = np.linspace(-1, 1, 25); D = np.stack([X, v], 1)[:, None] + (N + T * sig[:, None])[:, None] * (q * w)[None, :, None]
        XX, vv = D[..., 0], D[..., 1]; h = sol(XX, z0 + np.maximum(vv, 1.2)); bord = sol(XX, np.full_like(XX, z0 + 1.2)); haut = h + o + 1.1 * lisse(np.abs(XX), 158, 184) * lisse(vv, 0, 4); ye = float(sol(E[0], E[1] + z0)) + EP / 2 + 9.0; Y = haut.copy()
        for a in range(len(q)):
            i0 = int(np.argmax(vv[:, a] >= 0)); s_ = np.r_[0, np.cumsum(np.hypot(np.diff(XX[i0:, a]), np.diff(vv[i0:, a])))]; H = haut[i0:, a].copy(); H[-1] = ye; e = np.sort(len(H) - 1 - np.array(_hull(np.stack([-s_, H], 1)[::-1]))); B = np.interp(s_, s_[e], H[e]); b = B * .85 + H * .15; b[-1] = ye; b = np.maximum(b, haut[i0:, a]); g = np.convolve(np.pad(b, 14, mode="edge"), np.ones(29) / 29, "valid"); m = lisse(vv[i0:, a], 3, 16); Y[i0:, a] = np.maximum(b * (1 - m) + g * m, haut[i0:, a])
        Z = z0 + vv; r = vv < 0; th = np.clip(-vv / arc, 0, 1) * math.pi / 2; Y = np.where(r, bord + o * np.cos(th) - np.maximum(-vv - arc, 0), Y); Z = np.where(r, z0 - o * np.sin(th), Z); s.t, s.q, s.G = tt, q, np.stack([XX, Y, Z], -1); s.L = float(tt[-1]); s.vv = vv
        a, b = np.gradient(s.G, tt, axis=0), np.gradient(s.G, q, axis=1); s.Nn = u(np.cross(a, b)); s.Nn *= np.sign(s.Nn[-1, 12, 1]); s.ep = lambda t: EP + s.bout * lisse(np.asarray(t, float), s.L - 24, s.L - 9)

        class Fibre:                                         # ce que demandent panneaux() et la peinture : tangente et longueur
            L = s.L
            T = staticmethod(lambda t: s.repere(t)[1])
            P = staticmethod(lambda t: s.repere(t)[0])
        s.c = Fibre

    def lit(s, X, t, q):
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); i = np.clip(t / s.t[-1] * (len(s.t) - 1), 0, len(s.t) - 1.0001); j = np.clip((q + 1) / 2 * (len(s.q) - 1), 0, len(s.q) - 1.0001); a, b = i.astype(int), j.astype(int); x, y = (i - a)[..., None], (j - b)[..., None]; return X[a, b] * (1 - x) * (1 - y) + X[a + 1, b] * x * (1 - y) + X[a, b + 1] * (1 - x) * y + X[a + 1, b + 1] * x * y

    def F(s, cote):
        def f(t, q): t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); e = np.abs(q) > .985; return s.lit(s.G, t, q * (1 - .015 * e)) + u(s.lit(s.Nn, t, q)) * (cote * s.ep(t) / 2 * (1 - .55 * e))[..., None]
        return f

    def repere(s, t): t = np.asarray(t, float); a, b = np.clip(t - 1.5, 0, s.L), np.clip(t + 1.5, 0, s.L); T = u(s.lit(s.G, b, 0.0) - s.lit(s.G, a, 0.0)); n = u(s.lit(s.Nn, t, 0.0)); b = u(np.cross(n, T)); return s.lit(s.G, t, 0.0), T, np.cross(T, b), b

    def rangs(s):
        """Abscisses des rangs : serres sur l'arete, ou les rangs sont paralleles a elle."""
        v = s.vv[:, 12]; at = lambda x: float(np.interp(x, v, s.t)); a = [0.0, at(-7), at(-3.2), at(-1.3), at(-.1), at(2.2), at(8), at(18)]; return np.r_[a, np.linspace(a[-1], s.L, 11)[1:]]


def ventrale(sg): return Ventrale("ventrale_%s" % ("e" if sg > 0 else "a"), sg)


def positionneur():
    """Sangle courte qui tient la boucle : sort du creux au milieu et finit sous la boucle."""
    z = np.array([-1.9, 5, 26, 46, 66, 84]); y = sol(0 * z + 4, np.maximum(z, 3)) + EP / 2 + np.array([-1.4, .6, .6, .6, .6, .6]); P = np.stack([np.linspace(0, 4, 6), y, z], 1); T = np.gradient(P, axis=0); N = u(np.cross(T, np.array([1.0, 0, 0]))); return Sangle("positionneur", P, -N if N[2, 1] > 0 else N)


def toutes():
    """Liste (sangle, abscisses de la grille)."""
    O = []
    for sg in (1, -1): s = harnais(sg); O.append((s, SG.pas_courbure(s.c, 26, k0=.006)))
    for sg in (1, -1): s = ventrale(sg); O.append((s, s.rangs()))
    s = positionneur(); O.append((s, SG.pas_courbure(s.c, 6, k0=.006))); return O
