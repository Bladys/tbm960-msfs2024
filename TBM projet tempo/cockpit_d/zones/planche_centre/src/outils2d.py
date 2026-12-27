# -*- coding: utf-8 -*-
"""outils2d.py : surfaces de la planche, en mm locaux (x a droite, y en haut, z vers le pilote).
Contours toujours antihoraires vus de face. Une bande va de l'exterieur (ou du fond) vers l'interieur (ou l'avant) : ses faces sortent alors dans le bon sens, pour un bossage comme pour un creux."""
import math, sys
sys.dont_write_bytecode = True
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
if S not in sys.path: sys.path.insert(0, S)
import numpy as np
import geo
from geo import Piece, aire


def cadre(x0, x1, y0, y1, r, k=4, bas=(), dr=(), ha=(), ga=()):
    """Rectangle arrondi antihoraire, depuis le coin bas gauche. bas, dr (croissants), ha, ga (decroissants) : points de plus sur les cotes."""
    r = max(float(r), 1e-3); arc = lambda cx, cy, a: [(cx + r * math.cos(math.radians(a + 90 * i / k)), cy + r * math.sin(math.radians(a + 90 * i / k))) for i in range(k + 1)]
    return np.array(arc(x0 + r, y0 + r, 180) + [(x, y0) for x in bas] + arc(x1 - r, y0 + r, 270) + [(x1, y) for y in dr] + arc(x1 - r, y1 - r, 0) + [(x, y1) for x in ha] + arc(x0 + r, y1 - r, 90) + [(x0, y) for y in ga], float)


def reparti(a, b, pas):
    """Points reguliers entre a et b, bouts exclus, dans le sens a -> b."""
    n = max(1, round(abs(b - a) / pas)); return [a + (b - a) * i / n for i in range(1, n)]


def rond(cx, cy, r, n, a0=0.0):
    t = a0 + 2 * np.pi * np.arange(n) / n; return np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)


def en3(P, z):
    P = np.asarray(P, float); return np.c_[P[:, :2], np.full(len(P), float(z)) if np.isscalar(z) else (z(P[:, 0], P[:, 1]) if callable(z) else np.asarray(z, float))]


def decale(P, d, ferme=True):
    """Contour antihoraire rentre de d (d < 0 : agrandi), sommets en correspondance. d : nombre ou un par sommet."""
    P = np.asarray(P, float)[:, :2]; e = np.roll(P, -1, 0) - P; e = e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1)
    if not ferme: n[-1] = n[-2]
    p = np.roll(n, 1, 0)
    if not ferme: p[0] = n[0]
    m = n + p; m = m / np.maximum((m * n).sum(1), .3)[:, None]; return P + m * (d if np.isscalar(d) else np.asarray(d, float)[:, None])


def dedans(q, B):
    """Points q a l'interieur des contours B (pair-impair)."""
    q = np.asarray(q, float); c = np.zeros(len(q), int)
    for b in B:
        b = np.asarray(b, float)[:, :2]; a, d = b, np.roll(b, -1, 0); y = q[:, 1:2]; x = q[:, 0:1]; k = (a[None, :, 1] > y) != (d[None, :, 1] > y); dy = d[:, 1] - a[:, 1]; dy = np.where(np.abs(dy) < 1e-12, 1e-12, dy); c += (k & (x < a[None, :, 0] + (y - a[None, :, 1]) * ((d[:, 0] - a[:, 0]) / dy)[None])).sum(1)
    return c % 2 == 1


def distance(q, L):
    """Distance des points q aux lignes brisees L."""
    q = np.asarray(q, float); S0 = np.vstack([np.asarray(l, float)[:-1, :2] for l in L]); S1 = np.vstack([np.asarray(l, float)[1:, :2] for l in L]); d = S1 - S0; o = np.full(len(q), 1e9)
    for i in range(0, len(q), 4000):
        Q = q[i:i + 4000]; t = np.clip(((Q[:, None] - S0[None]) * d[None]).sum(2) / np.maximum((d ** 2).sum(1), 1e-12)[None], 0, 1); o[i:i + 4000] = np.linalg.norm(Q[:, None] - (S0[None] + t[..., None] * d[None]), axis=2).min(1)
    return o


def ferme(b):
    b = np.asarray(b, float); return np.vstack([b, b[:1]])


def lisse(P, n, boucle=False):
    """Courbe de Catmull-Rom passant par P, n points par intervalle."""
    P = np.asarray(P, float); m = len(P); O = []
    for i in range(m if boucle else m - 1):
        a, b, c, d = (P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]) if boucle else (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)])
        for t in np.arange(n) / n: O.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not boucle: O.append(P[-1])
    return np.array(O)


def conge(d0, z0, d1, z1, n):
    """Quart de rond du flanc (d0, z0) au plat (d1, z1) : n + 1 couples (retrait, z)."""
    return [(d0 + (d1 - d0) * (1 - math.cos(t)), z0 + (z1 - z0) * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 1)]


def doux(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def quadrangles(V, K, cle, garde=(), ecart=42.0):
    """Reunit deux a deux les triangles K (indices de V, points x, y) en quadrangles convexes, les plus carres d'abord. cle(t) : morceau de texture ; garde : aretes a ne pas effacer."""
    A = {}; garde = {tuple(sorted(e)) for e in garde}; C = [cle(t) for t in K]; O = []
    for i, t in enumerate(K):
        for a, b in zip(t, t[1:] + t[:1]): A.setdefault((min(a, b), max(a, b)), []).append(i)
    for e, l in A.items():
        if len(l) != 2 or e in garde or C[l[0]] != C[l[1]]: continue
        t, s = K[l[0]], K[l[1]]; k = next(j for j in range(3) if t[j] not in e); q = (t[k], t[(k + 1) % 3], next(v for v in s if v not in e), t[(k + 2) % 3]); P = V[list(q)]; u = np.roll(P, -1, 0) - P; w = np.roll(u, 1, 0); c = -(u * w).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1), 1e-12); x = w[:, 0] * u[:, 1] - w[:, 1] * u[:, 0]; g = np.degrees(np.arccos(np.clip(c, -1, 1)))
        if (x > 0).all() and np.abs(g - 90).max() < ecart: O.append((float(np.abs(g - 90).max()), l[0], l[1], q))
    pris = set(); R_ = []
    for _, i, j, q in sorted(O):
        if i in pris or j in pris: continue
        pris |= {i, j}; R_.append(q)
    return [t for i, t in enumerate(K) if i not in pris] + R_


def perce(L, t, marge):
    """Retire de la liste de mailles L celles que touche le contour t (elargi de marge) ; rend les autres et le bord antihoraire du vide."""
    c = t.mean(0); T = c + (t - c) * (1 + marge / np.linalg.norm(t[0] - c)); nd = lambda q: [a for i, a in enumerate(q) if np.hypot(a[0] - q[i - 1][0], a[1] - q[i - 1][1]) > 1e-6]; pris, reste = [], []
    for q in L: Q = np.array(nd(q), float); k = dedans(T, [Q]).any() or dedans(Q, [T]).any() or distance(np.array([c]), [ferme(Q)])[0] < np.linalg.norm(T[0] - c); (pris if k else reste).append(q)
    cle = lambda a: (round(float(a[0]) * 1e4), round(float(a[1]) * 1e4)); E = {}; P = {}
    for q in pris:
        q = nd(q)
        for a, b in zip(q, q[1:] + q[:1]): P[cle(a)] = a; E[(cle(a), cle(b))] = 1
    S = {a: b for a, b in E if (b, a) not in E}; a = next(iter(S)); O = []
    while len(O) < len(S): O.append(P[a]); a = S[a]
    assert a == cle(O[0]), "bord du vide ouvert"; return reste, np.array(O, float)


class Fab(Piece):
    """Piece a laquelle on ajoute des surfaces, chacune avec ses coordonnees de texture en mm."""

    def __init__(self):
        super().__init__(); self._n = 0

    def ilot(self):
        self._n += 1; return 4000.0 + 900.0 * self._n

    @staticmethod
    def _g(groupe, x, y):
        return 0.0 if groupe is None else 1500.0 * float(groupe(x, y))

    def region(self, boucles, z, fin, pas=0.0, dec=(0.0, 0.0), envers=False, groupe=None, lignes=(), points=()):
        """Surface z(x, y) entre des contours. lignes : aretes imposees (ouvertes). pas : maille interieure. envers : regarde vers -z. groupe(x, y) : numero de morceau, pour couper l'ilot de texture."""
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        B = [np.asarray(b, float)[:, :2] for b in boucles]; L = [np.asarray(l, float)[:, :2] for l in lignes]; P = np.vstack(B + L); E = []; o = 0
        for b in B: n = len(b); E += [(o + i, o + (i + 1) % n) for i in range(n)]; o += n
        for l in L: n = len(l); E += [(o + i, o + i + 1) for i in range(n - 1)]; o += n
        X = [np.asarray(points, float).reshape(-1, 2)] if len(points) else []
        if pas:
            lo, hi = B[0].min(0), B[0].max(0); nx, ny = max(1, round((hi[0] - lo[0]) / pas)), max(1, round((hi[1] - lo[1]) / pas)); G = np.stack(np.meshgrid(np.linspace(lo[0], hi[0], nx + 1)[1:-1], np.linspace(lo[1], hi[1], ny + 1)[1:-1]), -1).reshape(-1, 2)
            if len(G): G = G[distance(G, [ferme(b) for b in B] + L) > .45 * pas]
            if len(G): G = G[dedans(G, B)]
            if len(G): X.append(G)
        if X: P = np.vstack([P] + X)
        V, _, T, ov, *_ = delaunay_2d_cdt([Vector((float(a), float(b))) for a, b in P], E, [], 0, 2e-5); V = np.array([v[:] for v in V], float)
        for i, l in enumerate(ov):
            if l and l[0] < len(P): V[i] = P[l[0]]      # coordonnees exactes, pour souder aux bandes voisines
        T = [tuple(t) for t in T]; c = np.array([V[list(t)].mean(0) for t in T]); g = dedans(c, B); K = [t if aire(V[list(t)]) > 0 else tuple(reversed(t)) for t, k in zip(T, g) if k]; K = [t for t in K if abs(aire(V[list(t)])) > 1e-7]; Z = np.full(len(V), float(z)) if np.isscalar(z) else np.asarray(z(V[:, 0], V[:, 1]), float); U = []
        K = quadrangles(V, K, lambda t: self._g(groupe, *V[list(t)].mean(0)), [(i, i + 1) for i in ()]); 
        for t in K: q = V[list(t)]; d0 = self._g(groupe, *q.mean(0)); U.append([(x + dec[0] + d0, y + dec[1]) for x, y in q])
        if envers: K = [tuple(reversed(t)) for t in K]; U = [[(-a, b) for a, b in reversed(u)] for u in U]
        self.ajoute(np.c_[V, Z], K, U, fin); return self

    def faces(self, L, z, fin, dec=(0.0, 0.0), groupe=None):
        """Faces donnees une a une, points (x, y) antihoraires ; hauteur z(x, y), texture projetee de face."""
        V, F, U = [], [], []
        for q in L:
            r = []
            for a in q:
                if not r or np.hypot(a[0] - r[-1][0], a[1] - r[-1][1]) > 1e-6: r.append((float(a[0]), float(a[1])))
            if len(r) > 1 and np.hypot(r[0][0] - r[-1][0], r[0][1] - r[-1][1]) < 1e-6: r.pop()
            if len(r) < 3: continue
            assert aire(np.array(r)) > 0, ("face a l'envers", r)
            c = np.mean(r, 0); g = self._g(groupe, *c); F.append(tuple(range(len(V), len(V) + len(r)))); V += r; U.append([(x + dec[0] + g, y + dec[1]) for x, y in r])
        V = np.array(V); Z = np.full(len(V), float(z)) if np.isscalar(z) else np.asarray(z(V[:, 0], V[:, 1]), float); self.ajoute(np.c_[V, Z], F, U, fin); return self

    def _bande(self, a, b, uva, uvb, m, fin):
        """Quadrangles entre deux anneaux ; les cotes nuls disparaissent (triangles ou rien)."""
        n = len(a); V = np.vstack([a, b]); F, U = [], []
        for i in range(m):
            j = (i + 1) % n; g = [i, j, n + j, n + i]; u = [uva(i, 0), uva(i, 1), uvb(i, 1), uvb(i, 0)]; q, w = [], []
            for x, y in zip(g, u):
                if q and np.linalg.norm(V[x] - V[q[-1]]) < 1e-5: continue
                q.append(x); w.append(y)
            if len(q) > 1 and np.linalg.norm(V[q[0]] - V[q[-1]]) < 1e-5: q.pop(); w.pop()
            if len(q) > 2: F.append(tuple(q)); U.append(w)
        if F: self.ajoute(V, F, U, fin)

    def plan(self, anneaux, fin, dec=(0.0, 0.0), boucle=True, groupe=None):
        """Bandes entre contours en correspondance ; texture projetee de face, dans le meme ilot que la region voisine."""
        A = [np.asarray(a, float) for a in anneaux]; n = len(A[0]); fins = fin if isinstance(fin, (list, tuple)) else [fin] * (len(A) - 1)
        for a, b, f in zip(A, A[1:], fins):
            def uv(r):
                def h(i, s): j = (i + s) % n; q = (i + 1) % n; c = (a[i] + a[q] + b[i] + b[q]) / 4; return (r[j, 0] + dec[0] + self._g(groupe, c[0], c[1]), r[j, 1] + dec[1])
                return h
            self._bande(a, b, uv(a), uv(b), n if boucle else n - 1, f)
        return self

    def mur(self, anneaux, fin, boucle=True, lmax=170.0):
        """Parois : texture deroulee en rubans de lmax mm au plus."""
        A = [np.asarray(a, float) for a in anneaux]; n = len(A[0]); fins = fin if isinstance(fin, (list, tuple)) else [fin] * (len(A) - 1); m = n if boucle else n - 1; l = np.max([np.linalg.norm(np.roll(a, -1, 0) - a, axis=1) for a in A], axis=0)[:m]; L = np.r_[0, np.cumsum(l)]; H = np.r_[0, np.cumsum([np.linalg.norm(b - a, axis=1).max() for a, b in zip(A, A[1:])])]; base = self.ilot(); lot, deb = 0, 0.0; X = []
        if boucle and L[-1] > lmax: lmax = L[-1] / math.ceil(L[-1] / lmax) + 1e-6 + l.max() * .5
        for i in range(m):
            if L[i + 1] - deb > lmax and L[i] > deb: lot += 1; deb = L[i]
            X.append((base + L[i] - deb, base + L[i + 1] - deb, lot * (H[-1] + 6)))
        for q, (a, b, f) in enumerate(zip(A, A[1:], fins)): self._bande(a, b, lambda i, s, q=q: (X[i][s], X[i][2] + H[q]), lambda i, s, q=q: (X[i][s], X[i][2] + H[q + 1]), m, f)
        return self

    def fond(self, contour, z, fin, pas=0.0):
        """Face a la profondeur z, ilot de texture a part."""
        return self.region([contour], z, fin, pas, (self.ilot(), 0.0))

    def trou(self, contour, z0, zf, fin, fin_fond=None, bord=0.0, seg=1, cap=True):
        """Creux : paroi du bord (z0, nombre ou un par sommet) jusqu'a zf, puis fond. bord : arrondi du bord, pris sur l'ouverture (forme haute)."""
        C = np.asarray(contour, float)[:, :2]; z = np.full(len(C), float(z0)) if np.isscalar(z0) else np.asarray(z0, float); A = [en3(C, z)]
        if bord:
            for t in np.linspace(0, math.pi / 2, seg + 1)[1:]: A.append(en3(decale(C, bord * math.sin(t)), z - bord * (1 - math.cos(t))))
            C = decale(C, bord)
        A.append(en3(C, zf)); self.mur(A, fin)
        if cap: self.fond(C, zf, fin_fond or fin)
        return self

    def pose(self, p, dx=0.0, dy=0.0, dz=0.0, M=None):
        """Ajoute une autre piece ; ses ilots restent a part."""
        o = 200000.0 + 40000.0 * self._n; self._n += 1; q = p.T(geo.tra(dx, dy, dz) if M is None else M); q.uv = [[(a + o, b) for a, b in u] for u in q.uv]; self.v = np.vstack([self.v, q.v]) if len(self.v) else q.v
        n = len(self.v) - len(q.v); self.f += [tuple(i + n for i in f) for f in q.f]; self.uv += q.uv; self.m += q.m; return self
