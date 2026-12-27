# -*- coding: utf-8 -*-
"""noyau.py : petit noyau de geometrie des sieges (numpy seul, sans bpy).

Repere du siege S, en millimetres : X vers l'EXTERIEUR (porte pilote pour le siege gauche), Y vers le haut (0 = y 0 du repere H), Z vers le nez (0 = a -140).
Une NAPPE est une grille de points S(t, q) : t le long du profil, q en travers. Le meme calcul donne la forme basse, la maille moyenne (depliage, cuisson) et la forme haute."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator, Akima1DInterpolator

MM = 1 / 25.4


def u(v, ax=-1):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=ax, keepdims=True), 1e-12)


def lisse(x, a, b):
    """0 avant a, 1 apres b, raccord doux."""
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def bosse(x, c, l):
    """Cloche douce de demi-largeur l centree en c."""
    x = np.clip(np.abs((np.asarray(x, float) - c) / l), 0, 1); return (1 - x * x) ** 2


def pch(xs, ys):
    f = PchipInterpolator(xs, ys); a, b = xs[0], xs[-1]; return lambda x: f(np.clip(x, a, b))


def aki(xs, ys):
    f = CubicSpline(xs, ys, bc_type="natural"); a, b = xs[0], xs[-1]; return lambda x: f(np.clip(x, a, b))


class Courbe:
    """Courbe lisse par des points (2D ou 3D), parametree par sa longueur en mm."""

    def __init__(self, pts, n=4000, ferme=False, lisse_=True):
        p = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** .5)] if lisse_ else np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        if lisse_: q = CubicSpline(d, p, bc_type="natural")(np.linspace(0, d[-1], n))
        else: q = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in range(p.shape[1])], 1)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; self.L = float(self.s[-1]); self.q = q; self.d = np.gradient(q, self.s, axis=0); self.d = u(self.d)

    def P(self, s):
        s = np.asarray(s, float); e = np.clip(s, 0, self.L); r = np.stack([np.interp(e, self.s, self.q[:, i]) for i in range(self.q.shape[1])], -1); return r + (s - e)[..., None] * self.T(e)

    def T(self, s):
        s = np.clip(np.asarray(s, float), 0, self.L); return u(np.stack([np.interp(s, self.s, self.d[:, i]) for i in range(self.q.shape[1])], -1))

    def N(self, s):
        """Normale a gauche du sens de parcours (2D)."""
        t = self.T(s); return np.stack([-t[..., 1], t[..., 0]], -1)

    def abscisse(self, i, v, de=0.0):
        """Premiere abscisse apres de ou la coordonnee i vaut v."""
        k = np.nonzero((self.s[1:] > de) & ((self.q[:-1, i] - v) * (self.q[1:, i] - v) <= 0))[0]; k = k[0]; a, b = self.q[k, i], self.q[k + 1, i]; w = 0 if a == b else (v - a) / (b - a); return float(self.s[k] + w * (self.s[k + 1] - self.s[k]))


def normales(F, t, q, e=.02, eq=None):
    """Normale de la nappe F par differences ; le sens est celui de dF/dt x dF/dq."""
    eq = eq or e; a = F(t + e, q) - F(t - e, q); b = F(t, q + eq) - F(t, q - eq); return u(np.cross(a, b))


# ------------------------------------------------------------------ mailles
class Maille:
    """Sommets partages dans l'espace, coins separes : v (n,3) en mm, f liste de faces (3 ou 4 indices), par coin : normale, uv (mm), et par face : ilot et finition."""

    def __init__(self):
        self.v = np.zeros((0, 3)); self.f = np.zeros((0, 4), int); self.n = np.zeros((0, 4, 3)); self.uv = np.zeros((0, 4, 2)); self.ilot = []; self.fin = []

    def ajoute(self, v, f, n, uv, ilot, fin):
        k = len(self.v); f = np.asarray(f, int); self.v = np.vstack([self.v, v]); self.f = np.vstack([self.f, f + k]); self.n = np.concatenate([self.n, n]); self.uv = np.concatenate([self.uv, uv]); self.ilot += [ilot] * len(f); self.fin += [fin] * len(f); return self

    def plus(self, m):
        k = len(self.v); r = Maille(); r.v = np.vstack([self.v, m.v]); r.f = np.vstack([self.f, m.f + k]); r.n = np.concatenate([self.n, m.n]); r.uv = np.concatenate([self.uv, m.uv]); r.ilot = self.ilot + m.ilot; r.fin = self.fin + m.fin; return r

    def tris(self):
        a, b, c, d = self.f.T; q = c != d; return np.vstack([np.c_[a, b, c], np.c_[a, c, d][q]])

    def ntris(self):
        return int(len(self.f) + (self.f[:, 2] != self.f[:, 3]).sum())


def grille(nt, nq, retourne=False):
    """Faces d'une grille nt x nq de sommets (rang par rang)."""
    i = np.arange((nt - 1) * (nq - 1)); a = i // (nq - 1) * nq + i % (nq - 1); f = np.stack([a, a + nq, a + nq + 1, a + 1], 1); return f[:, ::-1] if retourne else f


def raffine(xs, k):
    """Intercale k-1 valeurs dans chaque intervalle."""
    xs = np.asarray(xs, float); return np.unique(np.concatenate([np.linspace(a, b, k + 1) for a, b in zip(xs[:-1], xs[1:])]))


# ------------------------------------------------------------------ dessin de points dans une image, par lots
def raster(p, tri, H, W, lot=6_000_000, eps=1e-6):
    """Pixels couverts par des triangles p (n,2) en pixels (x a droite, y en bas). Rend (pixel, triangle, b1, b2) concatenes ; centre du pixel (i + .5)."""
    a, b, c = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]; lo = np.floor(np.minimum(np.minimum(a, b), c) - .5).astype(int); hi = np.ceil(np.maximum(np.maximum(a, b), c) - .5).astype(int); lo = np.maximum(lo, 0); hi[:, 0] = np.minimum(hi[:, 0], W - 1); hi[:, 1] = np.minimum(hi[:, 1], H - 1); w, h = hi[:, 0] - lo[:, 0] + 1, hi[:, 1] - lo[:, 1] + 1
    den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); ok = (w > 0) & (h > 0) & (np.abs(den) > 1e-12); O = []
    cl = np.ceil(np.log2(np.maximum(w, 1) * np.maximum(h, 1))).astype(int); idx = np.nonzero(ok)[0]
    for k in np.unique(cl[idx]):
        I = idx[cl[idx] == k]; m = max(1, lot // (2 ** max(int(k), 0)))
        for s in range(0, len(I), m):
            J = I[s:s + m]; ww, hh = w[J], h[J]; n = ww * hh; t = np.repeat(J, n); r = np.arange(n.sum()) - np.repeat(np.r_[0, np.cumsum(n)[:-1]], n); wr = np.repeat(ww, n); x = lo[t, 0] + r % wr; y = lo[t, 1] + r // wr; X, Y = x + .5, y + .5
            l0 = ((b[t, 1] - c[t, 1]) * (X - c[t, 0]) + (c[t, 0] - b[t, 0]) * (Y - c[t, 1])) / den[t]; l1 = ((c[t, 1] - a[t, 1]) * (X - c[t, 0]) + (a[t, 0] - c[t, 0]) * (Y - c[t, 1])) / den[t]; g = (l0 >= -eps) & (l1 >= -eps) & (l0 + l1 <= 1 + eps); O.append((y[g] * W + x[g], t[g], l1[g], 1 - l0[g] - l1[g]))
    return [np.concatenate(z) for z in zip(*O)] if O else [np.zeros(0, int), np.zeros(0, int), np.zeros(0), np.zeros(0)]


def vue(lots, oeil, cible, haut=(0, 1, 0), f=1.6, L=900, H=900, fond=(236, 238, 241), sur=2, aretes=False):
    """Apercu ombre. lots : [(sommets mm, tris, normales par coin (n,3,3) ou None, couleur sRVB 0..255)]. Repere S."""
    from PIL import Image
    W, HH = L * sur, H * sur; e, c = np.asarray(oeil, float), np.asarray(cible, float); d = u(c - e); r = u(np.cross(d, haut)); h = np.cross(r, d); zb = np.full(W * HH, np.inf); im = np.ones((W * HH, 3)) * (np.array(fond) / 255) ** 2.2; k = f * HH / 2
    for v, tri, nc, col in lots:
        p = (v - e) @ np.stack([r, h, d], 1); z = np.maximum(p[:, 2], 1e-3); q = np.c_[W / 2 + k * p[:, 0] / z, HH / 2 - k * p[:, 1] / z]; dev = (z[tri] > 5).all(1); tri = tri[dev]; nc = nc[dev] if nc is not None else None
        px, t, b1, b2 = raster(q, tri, HH, W)
        if not len(px): continue
        b0 = 1 - b1 - b2; iz = b0 / z[tri[t, 0]] + b1 / z[tri[t, 1]] + b2 / z[tri[t, 2]]; zz = 1 / iz; o = np.lexsort((zz, px)); px, t, b0, b1, b2, zz = px[o], t[o], b0[o], b1[o], b2[o], zz[o]; g = np.r_[True, px[1:] != px[:-1]]; px, t, b0, b1, b2, zz = px[g], t[g], b0[g], b1[g], b2[g], zz[g]; g = zz < zb[px]; px, t, b0, b1, b2, zz = px[g], t[g], b0[g], b1[g], b2[g], zz[g]; zb[px] = zz
        if nc is None: n = u(np.cross(v[tri[t, 1]] - v[tri[t, 0]], v[tri[t, 2]] - v[tri[t, 0]]))
        else: n = u(nc[t, 0] * b0[:, None] + nc[t, 1] * b1[:, None] + nc[t, 2] * b2[:, None])
        P = v[tri[t, 0]] * b0[:, None] + v[tri[t, 1]] * b1[:, None] + v[tri[t, 2]] * b2[:, None]; V = u(e - P); gn = np.cross(v[tri[t, 1]] - v[tri[t, 0]], v[tri[t, 2]] - v[tri[t, 0]]); dos = (gn * V).sum(1) < 0; n = np.where(((n * V).sum(1) < 0)[:, None], u(n - 1.02 * (n * V).sum(1)[:, None] * V), n)
        L1, L2 = u(np.array([.45, .8, .55])), u(np.array([-.7, .35, .3])); dif = .30 + .62 * np.maximum(n @ L1, 0) + .22 * np.maximum(n @ L2, 0) + .10 * n[:, 1]; sp = np.maximum((n * u(V + L1)).sum(1), 0) ** 30 * .16; cl = (np.array(col) / 255) ** 2.2; c_ = cl[None] * dif[:, None] + sp[:, None]
        c_[dos] = c_[dos] * np.array([1.0, .25, .25]) if len(c_) else c_
        if aretes:
            bb = np.stack([b0, b1, b2], 1).min(1); lim = .02; c_[bb < lim] *= .55
        im[px] = c_
    im = im.reshape(HH, W, 3); im = im.reshape(H, sur, L, sur, 3).mean((1, 3)); return Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
