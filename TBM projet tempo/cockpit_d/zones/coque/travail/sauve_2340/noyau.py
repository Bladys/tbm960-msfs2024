# -*- coding: utf-8 -*-
"""noyau.py : surfaces de la coque. Tout est en pouces dans le repere H (x gauche, y haut, a nez). Sans bpy.
Nappe : surface reglee f(u, v) -> points ; stations de la forme basse (U, V) ; la forme haute reprend la meme surface, plus serree, avec ses details.
Les points de la forme basse sont donc exactement sur la forme haute."""
import sys, math; sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/ext")
import numpy as np, surface_fuselage as S, tolerie as T, cotes_fuselage as F
from scipy.interpolate import PchipInterpolator, CubicSpline
MM = 1 / 25.4; Y_PL = -15.6

# ---------------------------------------------------------------- peau deroulee : s = longueur d'arc depuis l'axe du toit (positif a gauche), a = axe du nez
def _z(a): return T._long(np.zeros(np.shape(a)), a)
def s_de(th, a): a = np.asarray(a, float); return T._long(np.asarray(th, float) * np.ones_like(a), a) - _z(a)
def th_de(s, a): a = np.asarray(a, float); return T.tour(T._angle(np.asarray(s, float) + _z(a), a))
_TAB = None
def _table():
    """table fine de la peau (s, a) -> x, y et normale, interpolee par splines : mille fois plus rapide que la surface d'origine"""
    global _TAB
    if _TAB is None:
        import os; from scipy.interpolate import RectBivariateSpline as RB; f = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/peau_table3.npz"; s_, a_ = np.arange(-80, 80.01, .25), np.arange(-176, -91.9, .25)
        if os.path.exists(f): q = np.load(f)["q"]
        else:
            A_, B_ = np.meshgrid(s_, a_, indexing="ij"); th = th_de(A_.ravel(), B_.ravel()); X = S.point(th, B_.ravel()); N = S.normale(th, B_.ravel()); q = np.concatenate([X[:, :2], N], 1).reshape(len(s_), len(a_), 5); np.savez_compressed(f, q=q)
        _TAB = [RB(s_, a_, q[..., i], kx=3, ky=3) for i in range(5)]
    return _TAB
def peau(s, a, d=0.0):
    """point a la distance d (negative vers l'interieur) de la peau, a l'abscisse d'arc s et a la station a"""
    s, a, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float), np.asarray(d, float)); h = s.shape; s, a, d = s.ravel(), a.ravel(), d.ravel(); q = [t.ev(s, a) for t in _table()]; N = np.stack(q[2:], 1); N /= np.linalg.norm(N, axis=1)[:, None]; return (np.stack([q[0], q[1], a], 1) + d[:, None] * N).reshape(h + (3,))
def norm_peau(s, a): s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); return unit(np.stack([t.ev(s.ravel(), a.ravel()) for t in _table()[2:]], 1)).reshape(s.shape + (3,))
def peau_exacte(s, a, d=0.0):
    """point a la distance d (negative vers l'interieur) de la peau, a l'abscisse d'arc s et a la station a"""
    s, a, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float), np.asarray(d, float)); h = s.shape; s, a, d = s.ravel(), a.ravel(), d.ravel(); th = th_de(s, a); return (S.point(th, a) + d[:, None] * S.normale(th, a)).reshape(h + (3,))
def s_y(y, a, c): y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return s_de(S.theta_y(y.ravel(), a.ravel(), c), a.ravel()).reshape(y.shape)
def s_x(x, a): x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); return s_de(S.theta_x(x.ravel(), a.ravel()), a.ravel()).reshape(x.shape)
def sa(P): P = np.asarray(P, float).reshape(-1, 3); return np.stack([s_de(np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])), P[:, 2]), P[:, 2]], 1)
def x_peau(y, a, c, d):
    """|x| de la surface de profondeur d, a la hauteur reelle y"""
    y, a, d = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float), np.asarray(d, float)); h = y.shape; y, a, d = y.ravel(), a.ravel(), d.ravel(); t = y.copy()
    for _ in range(6): P = S.flanc(t, a, c) + d[:, None] * S.normale(S.theta_y(t, a, c), a); t = t + y - P[:, 1]
    return np.abs(P[:, 0]).reshape(h)
def y_peau(x, a, d):
    """hauteur de la surface de profondeur d sous le toit, a l'abscisse reelle x"""
    x, a, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float), np.asarray(d, float)); h = x.shape; x, a, d = x.ravel(), a.ravel(), d.ravel(); u = x.copy()
    for _ in range(6): P = S.toit(u, a) + d[:, None] * S.normale(S.theta_x(u, a), a); u = u + x - P[:, 0]
    return P[:, 1].reshape(h)
def contour(nom, e=0.0):
    """contour d'une ouverture dans la carte (s, a), sens direct, decale de e vers l'exterieur"""
    k, C = F.contour(nom); D = T.decale(C, e) if e else C; return T.direct(sa(k.point(D)))

# ---------------------------------------------------------------- courbes et surfaces
def pch(x, table): q = np.array(sorted(table), float); return PchipInterpolator(q[:, 0], q[:, 1], extrapolate=True)(np.clip(x, q[0, 0], q[-1, 0]))
def lin(x, table): q = np.array(sorted(table), float); return np.interp(x, q[:, 0], q[:, 1])
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-15)
class Courbe:
    """courbe lisse par des points ; param = longueur de corde de 0 a 1 ; casse : indices des angles vifs ; ferme : boucle"""
    def __init__(self, P, casse=(), ferme=False, droit=False):
        P = np.asarray(P, float); P = np.r_[P, P[:1]] if ferme else P; g = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-9]; P = P[g]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; self.L = t[-1]; self.t = t / t[-1]; self.P = P; self.f = []; B = sorted({0, len(P) - 1} | set(casse)); self.B = self.t[B]
        for i, j in zip(B[:-1], B[1:]):
            if droit or j - i == 1: self.f.append(lambda q, i=i, j=j: np.stack([np.interp(q, self.t[i:j + 1], P[i:j + 1, k]) for k in range(P.shape[1])], -1))
            else: self.f.append(CubicSpline(self.t[i:j + 1], P[i:j + 1], bc_type="periodic" if ferme and len(B) == 2 else "natural"))
    def __call__(self, q):
        q = np.asarray(q, float); h = q.shape; q = np.clip(q.ravel(), 0, 1); o = np.zeros((len(q), self.P.shape[1])); k = np.clip(np.searchsorted(self.B, q, "right") - 1, 0, len(self.f) - 1)
        for i in range(len(self.f)):
            m = k == i
            if m.any(): o[m] = self.f[i](q[m])
        return o.reshape(h + (self.P.shape[1],))
def serre(V, m):
    """stations V, chaque intervalle coupe en m[i] parts"""
    V = np.asarray(V, float); return np.r_[np.concatenate([a + (b - a) * np.arange(k) / k for a, b, k in zip(V[:-1], V[1:], m)]), V[-1:]]
def ix(V, x): return int(np.abs(np.asarray(V, float) - x).argmin())
def reg(P, n, casse=(), ferme=False): return Courbe(P, casse, ferme)(np.linspace(0, 1, n))
def dense(U, k):
    """k intervalles par intervalle"""
    U = np.asarray(U, float); return np.r_[np.concatenate([a + (b - a) * np.arange(k) / k for a, b in zip(U[:-1], U[1:])]), U[-1:]] if k > 1 else U
class Grille:
    """surface par grille de points de controle (m, n, 3) : spline cubique dans les deux sens, angles vifs aux indices cu et cv. Parametres : indices des lignes et des colonnes."""
    def __init__(self, G, cu=(), cv=(), du=False, dv=False):
        self.G = np.asarray(G, float); m, n = self.G.shape[:2]; self.fu = self._axe(m, cu, du, 0); self.n = n; self.m = m; self.cv, self.dv = cv, dv
    def _pas(self, axe):
        d = np.linalg.norm(np.diff(self.G, axis=axe), axis=2); d = d.mean(1 - axe) if axe == 0 else d.mean(0); return np.r_[0, np.cumsum(np.maximum(d, 1e-6))]
    def _axe(self, m, casse, droit, axe):
        t = self._pas(axe); B = sorted({0, m - 1} | set(casse)); return t, B, droit
    @staticmethod
    def _inter(t, B, droit, Y, q):
        """Y (m, ...) aux abscisses t ; q en indices"""
        x = np.interp(q, np.arange(len(t)), t); o = np.zeros((len(q),) + Y.shape[1:]); B = list(B); k = np.clip(np.searchsorted(B, q, "right") - 1, 0, len(B) - 2)
        for i in range(len(B) - 1):
            g = k == i
            if not g.any(): continue
            a, b = B[i], B[i + 1]; ys = Y[a:b + 1]; ts = t[a:b + 1]
            if droit or b - a == 1: j = np.clip(np.searchsorted(ts, x[g], "right") - 1, 0, len(ts) - 2); w = ((x[g] - ts[j]) / (ts[j + 1] - ts[j])).reshape((-1,) + (1,) * (Y.ndim - 1)); o[g] = ys[j] * (1 - w) + ys[j + 1] * w
            else: o[g] = CubicSpline(ts, ys, bc_type="natural")(x[g])
        return o
    def grille(self, U, V):
        t, B, d = self.fu; A = self._inter(t, B, d, self.G, np.asarray(U, float)); tv = self._pas(1) if getattr(self, "tv", None) is None else self.tv; Bv = sorted({0, self.n - 1} | set(self.cv)); return np.moveaxis(self._inter(tv, Bv, self.dv, np.moveaxis(A, 1, 0), np.asarray(V, float)), 0, 1)

NAPPES = []
class Nappe:
    """une nappe rectangulaire de quadrangles. f(U, V) -> (m, n, 3) ; U, V stations basses ; fin : matiere (nom, ou fonction (i, j) -> nom par bande) ; vers : point ou direction du cote vu ; ku, kv : serrage de la forme haute ; noeud : objet ; ile : nom d'ilot"""
    def __init__(self, noeud, ile, f, U, V, fin, vers=None, ku=4, kv=4, boucle=False, retourne=False, ech=1.0, sym=None, douce=True, bandes=None, details=None, cache=0.0, trous=()):
        self.trous = list(trous); self.noeud, self.ile, self.f, self.U, self.V, self.fin, self.ku, self.kv, self.boucle, self.ech, self.sym, self.douce, self.bandes, self.details, self.cache = noeud, ile, f, np.asarray(U, float), np.asarray(V, float), fin, ku, kv, boucle, ech, sym, douce, bandes, details or [], cache
        self.P = f(self.U, self.V); self.ret = retourne
        if vers is not None:
            N = np.cross(self.P[1:, :-1] - self.P[:-1, :-1], self.P[:-1, 1:] - self.P[:-1, :-1]); C = self.P[:-1, :-1]; v = np.asarray(vers, float); d = (v - C) if np.linalg.norm(v) > 1.5 else np.broadcast_to(v, C.shape); self.ret = (N * d).sum() < 0
        NAPPES.append(self)
    def stations(self, haute=False, k=None):
        if not haute: return self.U, self.V
        ku, kv = (self.ku, self.kv) if k is None else (k, k); f = lambda A, m, plus: np.unique(np.round(np.r_[dense(A, m), [x for x in plus if A[0] < x < A[-1]]], 7)); return f(self.U, ku, getattr(self, "U_plus", ())), f(self.V, kv, getattr(self, "V_plus", ()))
    def _ij(self, U, V):
        """cellules presentes (hors trous) et leur cellule basse"""
        i, j = np.meshgrid(np.arange(len(U) - 1), np.arange(len(V) - 1), indexing="ij"); bi = np.clip(np.searchsorted(self.U, (U[1:] + U[:-1]) / 2) - 1, 0, len(self.U) - 2)[i]; bj = np.clip(np.searchsorted(self.V, (V[1:] + V[:-1]) / 2) - 1, 0, len(self.V) - 2)[j]; g = np.ones(i.shape, bool)
        for i0, i1, j0, j1 in self.trous: g &= ~((bi >= i0) & (bi < i1) & (bj >= j0) & (bj < j1))
        return i[g], j[g]
    def finitions(self, haute=False, k=None):
        """finition de chaque quadrangle, dans l'ordre de quads() ; fin(u, v) quand ce n'est pas un nom"""
        U, V = self.stations(haute, k); i, j = self._ij(U, V); u, v = (U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2; return np.array([self.fin] * len(u)) if isinstance(self.fin, str) else np.asarray(self.fin(u, v))
    def surface(self, U, V, haute=True):
        """points de la surface, reliefs compris. relief = [(fonction(P, u, v) -> hauteur en pouces vers celui qui regarde, 'haut' ou 'tout')]"""
        P = ((getattr(self, "f_haut", None) if haute else None) or self.f)(np.asarray(U, float), np.asarray(V, float)); L = [h for h, ou in getattr(self, "relief", ()) if haute or ou == "tout"]
        if not L or min(P.shape[:2]) < 2: return P
        du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = unit(np.cross(du, dv)) * (-1 if self.ret else 1); u, v = np.meshgrid(U, V, indexing="ij"); h = sum(g(P, u, v) for g in L); return P + N * h[..., None]
    def quads(self, U, V):
        i, j = self._ij(U, V); n = len(V); a = i * n + j; q = np.stack([a, a + n, a + n + 1, a + 1], 1); return q[:, ::-1] if self.ret else q
    def maille(self, haute=False, k=None):
        U, V = self.stations(haute, k); P = self.surface(U, V, haute); return P.reshape(-1, 3), self.quads(U, V)
    @property
    def tris(self): return 2 * len(self._ij(self.U, self.V)[0])
class Brut:
    """maille toute faite (surpiqures, vis en serie) ; haut_seul : seulement dans la forme haute"""
    def __init__(self, noeud, ile, V, Q, fin, haut_seul=True): self.noeud, self.ile, self.v, self.q, self.fin, self.haut_seul, self.sym, self.ech, self.boucle, self.U, self.V, self.trous = noeud, ile, np.asarray(V, float), np.asarray(Q, int), fin, haut_seul, None, 1.0, False, [0], [0], []; NAPPES.append(self)
    def maille(self, haute=False, k=None): return self.v, self.q
    def finitions(self, haute=False, k=None): return np.array([self.fin] * len(self.q))
    @property
    def tris(self): return 0 if self.haut_seul else 2 * len(self.q)
class Double(Brut):
    """maille toute faite, avec une forme basse (vb, qb) et une forme haute (vh, qh)"""
    def __init__(self, noeud, ile, bas_, haut_, fin): Brut.__init__(self, noeud, ile, bas_[0], bas_[1], fin, haut_seul=False); self.h = (np.asarray(haut_[0], float), np.asarray(haut_[1], int))
    def maille(self, haute=False, k=None): return self.h if haute else (self.v, self.q)
    def finitions(self, haute=False, k=None): return np.array([self.fin] * len(self.maille(haute)[1]))
    @property
    def tris(self): return int(sum(2 if len(set(q)) == 4 else 1 for q in self.q.tolist()))
def simplifie(P, tol):
    """contour ferme (n, 2 ou 3) reduit : aucun point supprime n'est a plus de tol du trait"""
    P = np.asarray(P, float); n = len(P); d = np.linalg.norm(P - P[0], axis=1); g = {0, int(d.argmax())}
    def coupe_(a, b):
        ix_ = np.arange(a + 1, b); 
        if not len(ix_): return
        A, B = P[a], P[b % n]; u = B - A; l = np.linalg.norm(u); t = np.clip(((P[ix_] - A) @ u) / max(l * l, 1e-12), 0, 1); e = np.linalg.norm(P[ix_] - A - t[:, None] * u, axis=1); k = int(e.argmax())
        if e[k] > tol: g.add(int(ix_[k])); coupe_(a, int(ix_[k])); coupe_(int(ix_[k]), b)
    k = int(d.argmax()); coupe_(0, k); coupe_(k, n); return P[sorted(g)]
def tour_ccw(P, i=0, j=2):
    """meme contour, dans le sens direct du plan (axe i, axe j)"""
    A = P[:, i] * np.roll(P[:, j], -1) - np.roll(P[:, i], -1) * P[:, j]; return P if A.sum() > 0 else P[::-1]
def couronne(O, I, fond, i=0, j=2):
    """bande de triangles entre le contour exterieur O et le trou I (3D, deux nombres de points quelconques), puis paroi I -> fond ; vue cote -y"""
    O, I = np.asarray(O, float), np.asarray(I, float); c = (I.min(0) + I.max(0)) / 2; e = (I.max(0) - I.min(0)) / 2; an = lambda P: np.arctan2((P[:, j] - c[j]) / e[j], (P[:, i] - c[i]) / e[i]); n, m = len(O), len(I); ao, ai = an(O), an(I); k0 = int(ao.argmin()); O, ao = np.roll(O, -k0, 0), np.roll(ao, -k0); k1 = int(ai.argmin()); I, fond, ai = np.roll(I, -k1, 0), np.roll(np.asarray(fond, float), -k1, 0), np.roll(ai, -k1); ao, ai = np.r_[ao, ao[0] + 2 * math.pi], np.r_[ai, ai[0] + 2 * math.pi]; T = []; a = b = 0
    while a < n or b < m:
        if b >= m or (a < n and (ao[a] + ao[a + 1]) / 2 <= (ai[b] + ai[b + 1]) / 2): T.append((a % n, (a + 1) % n, n + b % m, n + b % m)); a += 1
        else: T.append((a % n, n + (b + 1) % m, n + b % m, n + b % m)); b += 1
    T += [(n + k, n + (k + 1) % m, n + m + (k + 1) % m, n + m + k) for k in range(m)]; return np.concatenate([O, I, fond]), np.array(T)
def miroir(N, noeud=None, ile=None, **k):
    """copie en miroir gauche-droite d'une nappe, meme ilot de texture"""
    q = Nappe(noeud or N.noeud, ile or N.ile + "_M", lambda U, V, f=N.f: f(U, V) * [-1, 1, 1], N.U, N.V, N.fin, None, N.ku, N.kv, N.boucle, not N.ret, N.ech, N.ile, N.douce, N.bandes, N.details, N.cache, N.trous); return q
def tri(q): return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def grille(noeud, ile, G, fin, su=1, sv=1, cu=(), cv=(), du=False, dv=False, **k):
    """nappe par points de controle ; su, sv : nombre de mailles basses par intervalle (nombre ou liste)"""
    G = np.asarray(G, float); m, n = G.shape[:2]; g = Grille(G, cu, cv, du, dv); su = [su] * (m - 1) if np.ndim(su) == 0 else su; sv = [sv] * (n - 1) if np.ndim(sv) == 0 else sv
    st = lambda s: np.r_[np.concatenate([i + np.arange(c) / c for i, c in enumerate(s)]), float(len(s))]; return Nappe(noeud, ile, g.grille, st(su), st(sv), fin, **k)
def boite(N):
    P = np.concatenate([n.P.reshape(-1, 3) for n in N]); return P.min(0).round(2).tolist(), P.max(0).round(2).tolist()

# ---------------------------------------------------------------- formes de revolution, pavés, tubes : memes nappes
def repere(o, n, u=(0, 0, 1)):
    """matrice 4 x 4 : Z = n (vers celui qui regarde), X proche de u, Y = Z x X"""
    n = unit(n); u = np.asarray(u, float); x = unit(u - n * (u @ n)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(n, x), n, o; return M
def ap(M, P): P = np.asarray(P, float); return P @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]
def rot(axe, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); R = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axe]; R[i, i] = R[j, j] = c; R[i, j], R[j, i] = -s, s; return R
def tra(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def profil(noeud, ile, prof, M, fin, n=24, arc=(0, 360), casse=None, kv=1, **k):
    """revolution autour de Z : prof = [(z, r)...] ; toutes les aretes du profil sont vives sauf si casse=()"""
    p = np.asarray(prof, float); w = np.linspace(math.radians(arc[0]), math.radians(arc[1]), n + 1); G0 = lambda W: np.stack([p[None, :, 1] * np.cos(W)[:, None], p[None, :, 1] * np.sin(W)[:, None], np.broadcast_to(p[None, :, 0], (len(W), len(p)))], -1)
    c = range(len(p)) if casse is None else casse; t = np.r_[0, np.cumsum(np.maximum(np.hypot(*np.diff(p, axis=0).T), 1e-6))]; B = sorted({0, len(p) - 1} | set(c))
    def f(U, V): q = Grille._inter(t, B, False, p, np.asarray(V, float)); W = np.interp(U, np.arange(n + 1), w); return ap(M, np.stack([q[None, :, 1] * np.cos(W)[:, None], q[None, :, 1] * np.sin(W)[:, None], np.broadcast_to(q[None, :, 0], (len(W), len(q)))], -1))
    k.setdefault("ku", 3); N = Nappe(noeud, ile, f, np.arange(n + 1), np.arange(len(p)), fin, None, kv=kv, boucle=abs(arc[1] - arc[0]) == 360, **k); return N
def tube(noeud, ile, C, r, fin, n=10, pas=.6, bouts=True, r2=None, **k):
    """tube le long d'une courbe lisse C (points), rayon r (nombre ou liste aux points)"""
    c = Courbe(C) if not isinstance(C, Courbe) else C; m = max(2, int(math.ceil(c.L / pas))); rr = np.broadcast_to(np.asarray(r, float), (2,)) if np.ndim(r) == 0 else np.asarray(r, float); q = np.linspace(0, 1, 400); P = c(q); t = unit(np.gradient(P, axis=0)); N = np.zeros_like(P); a = np.array([0, 1., 0]) if abs(t[0, 1]) < .9 else np.array([1., 0, 0]); N[0] = unit(a - t[0] * (a @ t[0]))
    for i in range(1, len(q)): N[i] = unit(N[i - 1] - t[i] * (N[i - 1] @ t[i]))
    B = np.cross(t, N); R_ = np.interp(q, np.linspace(0, 1, len(rr)), rr)
    def f(U, V): i = np.asarray(V, float) / m; e = lambda A: np.stack([np.interp(i, q, A[:, j]) for j in range(3)], -1); W = np.asarray(U, float) / n * 2 * math.pi; p, u, v, rad = e(P), e(N), e(B), np.interp(i, q, R_); return p[None] + rad[None, :, None] * (np.cos(W)[:, None, None] * u[None] + np.sin(W)[:, None, None] * v[None])
    N_ = Nappe(noeud, ile, f, np.arange(n + 1), np.arange(m + 1), fin, None, ku=2, kv=2, boucle=True, **k); P0 = N_.P; g = np.cross(P0[1, 0] - P0[0, 0], P0[0, 1] - P0[0, 0]); N_.ret = float(g @ (P0[0, 0] - c(np.array([0.]))[0])) < 0; return N_
def adouci(P, r, pas=12):
    """polygone (n, 2) a coins arrondis, avec le MEME nombre de points pour des rayons differents : pas = segments par coin"""
    P = np.asarray(P, float); n = len(P); r = [r] * n if np.ndim(r) == 0 else r; o = []
    for i in range(n):
        p, q, s = P[i - 1], P[i], P[(i + 1) % n]; u, v = unit(p - q), unit(s - q); an = math.acos(np.clip(u @ v, -1, 1)); t = r[i] / math.tan(an / 2) if an > 1e-3 else 0; t = min(t, .499 * np.linalg.norm(p - q), .499 * np.linalg.norm(s - q)); ra = t * math.tan(an / 2); c = q + unit(u + v) * ra / math.sin(an / 2); a, b = q + u * t - c, q + v * t - c; t0 = math.atan2(a[1], a[0]); d = (math.atan2(b[1], b[0]) - t0 + math.pi) % (2 * math.pi) - math.pi; w = t0 + d * np.linspace(0, 1, pas + 1); o.append(c + ra * np.stack([np.cos(w), np.sin(w)], 1))
    return np.concatenate(o)
def rect(l, h, r=0.0, cx=0.0, cy=0.0, pas=3): return adouci([(cx + l / 2, cy - h / 2), (cx + l / 2, cy + h / 2), (cx - l / 2, cy + h / 2), (cx - l / 2, cy - h / 2)], r, pas)
def rentre(C, d):
    """contour ferme (n, 2) direct, rentre de d (memes points)"""
    C = np.asarray(C, float); A = .5 * float((C[:, 0] * np.roll(C[:, 1], -1) - np.roll(C[:, 0], -1) * C[:, 1]).sum()); e = np.roll(C, -1, 0) - C; e /= np.linalg.norm(e, axis=1)[:, None] + 1e-12; n = np.stack([-e[:, 1], e[:, 0]], 1) * np.sign(A); m = n + np.roll(n, 1, 0); q = (m * n).sum(1); return C + m / np.maximum(q, .35)[:, None] * d
def pave(noeud, ile, C, z0, z1, M, fin, c=.03, bas=False, fond=None, pas=None, **k):
    """prisme a contour C (n, 2), de z0 a z1, arete haute chanfreinee c ; dessus en disque de quadrangles vers le centre"""
    C = np.asarray(C, float); A = float((C[:, 0] * np.roll(C[:, 1], -1) - np.roll(C[:, 0], -1) * C[:, 1]).sum()); C = C if A > 0 else C[::-1]; n = len(C); L = ([(C, z0)] if not bas else [(rentre(C, c), z0), (C, z0 + c)]) + [(C, z1 - c), (rentre(C, c), z1)]; G = np.array([[np.r_[p, z] for p in np.r_[K, K[:1]]] for K, z in L]); N = [grille(noeud, ile + "_T", ap(M, np.moveaxis(G, 0, 1)), fin, du=True, dv=True, cu=range(n + 1), cv=range(len(L)), ku=1, kv=1, vers=None, **k)]
    N[0].ret = _dehors(N[0], M); N.append(couvercle(noeud, ile + "_D", rentre(C, c), z1, M, fin if fond is None else fond, **k)); return N
def _dehors(N, M):
    P = N.P; c = ap(M, [[0, 0, 0]])[0]; Z = np.asarray(M)[:3, 2]; C = P[:, :].mean((0, 1)); g = np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]); d = P[:-1, :-1] - C; d = d - (d @ Z)[..., None] * Z; return (g * d).sum() < 0
def couvercle(noeud, ile, C, z, M, fin, **k):
    """face plane d'un contour convexe ou presque : bandes de quadrangles entre les deux moities du contour"""
    C = np.asarray(C, float); n = len(C); h = n // 2; w = C.max(0) - C.min(0); ax = 0 if w[0] >= w[1] else 1; i0 = int(np.lexsort((np.abs(C[:, 1 - ax] - C[:, 1 - ax].mean()), C[:, ax]))[0]); D = np.roll(C, -i0, 0); A = D[:h + 1]; B = np.r_[D[:1], D[:h - 1:-1]] if n % 2 == 0 else np.r_[D[:1], D[:h:-1]]; m = min(len(A), len(B)); A = A[:m] if len(A) == m else np.r_[A[:m - 1], A[-1:]]; B = B[:m] if len(B) == m else np.r_[B[:m - 1], B[-1:]]
    G = np.stack([np.c_[A, np.full(m, z)], np.c_[B, np.full(m, z)]], 1); N = grille(noeud, ile, ap(M, G), fin, du=True, dv=True, ku=1, kv=1, **k); q = N.P; g = np.cross(q[1:, 0] - q[:-1, 0], q[:-1, 1] - q[:-1, 0]).sum(0); N.ret = float(g @ np.asarray(M)[:3, 2]) < 0; return N

# ---------------------------------------------------------------- peau : point -> (s, a, d)
def sad(P):
    """points H -> (s, a, d) : pied de la normale sur la peau et profondeur"""
    P = np.asarray(P, float); h = P.shape[:-1]; P = P.reshape(-1, 3); q = sa(P); s, a, d = q[:, 0], q[:, 1].copy(), np.zeros(len(P))
    for _ in range(14):
        X = peau(s, a, d); r = P - X; es = (peau(s + .05, a, d) - peau(s - .05, a, d)) / .1; ea = (peau(s, a + .05, d) - peau(s, a - .05, d)) / .1; N = norm_peau(s, a); M = np.stack([es, ea, N], -1); k = np.linalg.solve(M + 1e-9 * np.eye(3), r[..., None])[..., 0]; k = np.clip(k, -4, 4); s = np.clip(s + k[:, 0], -79, 79); a = np.clip(a + k[:, 1], -175, -92.5); d = d + k[:, 2]
    return np.stack([s, a, d], 1).reshape(h + (3,))
def tour_bloc(bloc):
    """indices (i, j) du tour du bloc, et leur place (p, q) dans le carre [-1, 1] x [-1, 1]"""
    i0, i1, j0, j1 = bloc; T_ = [(i, j0) for i in range(i0, i1)] + [(i1, j) for j in range(j0, j1)] + [(i, j1) for i in range(i1, i0, -1)] + [(i0, j) for j in range(j1, j0, -1)]; T_ = np.array(T_); return T_, np.stack([2 * (T_[:, 0] - i0) / (i1 - i0) - 1, 2 * (T_[:, 1] - j0) / (j1 - j0) - 1], 1)
def en_rond(pq):
    """le tour du carre devient un cercle : coins a 45 degres, points a angles egaux sur chaque cote"""
    p, q = pq[:, 0], pq[:, 1]; k = math.pi / 4; t = np.where(q <= -1, -math.pi / 2 + p * k, np.where(p >= 1, q * k, np.where(q >= 1, math.pi / 2 - p * k, math.pi - q * k))); return np.stack([np.cos(t), np.sin(t)], 1)
def paires(f, u, v):
    """valeurs de la nappe f aux couples (u[i], v[i])"""
    u, v = np.asarray(u, float), np.asarray(v, float); uu, iu = np.unique(np.round(u, 9), return_inverse=True); vv, iv = np.unique(np.round(v, 9), return_inverse=True)
    if len(uu) < 2: uu = np.r_[uu, uu + 1e-6]
    if len(vv) < 2: vv = np.r_[vv, vv + 1e-6]
    return f(uu, vv)[iu.ravel(), iv.ravel()]
def angles_tour(T2, melange=.5):
    """angles des points du tour vus du centre, en partie egalises"""
    w = np.unwrap(np.arctan2(T2[:, 1], T2[:, 0])); n = len(w); s = np.sign(w[-1] - w[0]); e = s * np.arange(n) * 2 * math.pi / n; return w * (1 - melange) + (e + (w - e).mean()) * melange
def bague_ronde(noeud, ile, N, bloc, M, r, fin, rangs=5, levre=(), melange=.4, plat=1.0, pc=.6, **k):
    """raccord lisse (surface d'energie minimale) entre la nappe N, dont on retire le bloc, et une ellipse de rayons r posee dans le plan Z = 0 du repere M (pouces). levre = [(dr, z)...] : rangs suivants, vers l'interieur du trou. plat : raideur du depart dans le plan de l'ellipse"""
    if bloc not in N.trous: N.trous.append(tuple(bloc))
    ij, pq = tour_bloc(bloc); n = len(ij); us, vs = N.U[ij[:, 0]], N.V[ij[:, 1]]; T_ = N.P[ij[:, 0], ij[:, 1]]; e = 1e-3; dp = np.where(pq[:, 0] <= -1 + 1e-9, -1, np.where(pq[:, 0] >= 1 - 1e-9, 1, 0)); dq = np.where(pq[:, 1] <= -1 + 1e-9, -1, np.where(pq[:, 1] >= 1 - 1e-9, 1, 0))
    Mi = np.linalg.inv(M); Q = ap(Mi, T_); w = angles_tour(Q[:, :2] / np.asarray(r, float), melange); el = lambda dr, z: ap(M, np.stack([(r[0] + dr) * np.cos(w), (r[1] + dr) * np.sin(w), np.full(n, z)], 1)); C = el(0, 0); l = np.linalg.norm(C - T_, axis=1) / rangs
    pas = lambda a, b: (lambda A, B: unit(np.where((np.linalg.norm(A, axis=1) > 1e-7)[:, None], A, -B)))(paires(N.f, us + a * e, vs + b * e) - T_, paires(N.f, us - a * e, vs - b * e) - T_); deh = np.zeros((n, 3)); g = dp != 0; deh[g] += pas(dp, 0 * dq)[g]; g = dq != 0; deh[g] += pas(0 * dp, dq)[g]; deh = unit(deh); F0 = T_ + deh * l[:, None]; F1 = C + (el(-1e-2, 0) - C) / 1e-2 * (l * plat)[:, None]
    m = rangs + 3; X = np.zeros((m, n, 3)); X[0], X[1], X[-2], X[-1] = F0, T_, C, F1; ix = lambda a, b: a * n + b % n; nt = m * n; L = np.zeros((nt, nt))      # rangs : -1, 0, 1 .. rangs - 1, rangs, rangs + 1
    for a in range(1, m - 1):
        for b in range(n): L[ix(a, b), ix(a, b)] = -2 - 2 * pc; L[ix(a, b), ix(a - 1, b)] += 1; L[ix(a, b), ix(a + 1, b)] += 1; L[ix(a, b), ix(a, b - 1)] += pc; L[ix(a, b), ix(a, b + 1)] += pc
    B = L @ L; li = np.array([ix(a, b) for a in range(2, m - 2) for b in range(n)]); fi = np.array([i for i in range(nt) if i not in set(li)]); Y = X.reshape(-1, 3); Y[li] = np.linalg.solve(B[np.ix_(li, li)], -B[np.ix_(li, fi)] @ Y[fi]); X = Y.reshape(m, n, 3)[1:-1]; X = np.concatenate([X] + [el(dr, z)[None] for dr, z in levre]); X = np.moveaxis(X, 0, 1); q = 3; Xe = np.concatenate([X[-q:], X, X[:q + 1]]); gr = Grille(Xe, cv=range(rangs, X.shape[1])); uw, vw = np.r_[us, us[:1]], np.r_[vs, vs[:1]]
    def f(U, V):
        U, V = np.asarray(U, float), np.asarray(V, float); S = gr.grille(U + q, V); c = np.clip(1 - V, 0, 1)[None, :, None]
        if c.any(): t = np.arange(n + 1); S = S + (paires(N.f, np.interp(U, t, uw), np.interp(U, t, vw))[:, None] - gr.grille(U + q, np.array([0.]))) * c
        return S
    b = Nappe(noeud, ile, f, np.arange(n + 1), np.arange(X.shape[1]), fin, boucle=True, **k); a = b.P; g = np.cross(a[1:, 0] - a[:-1, 0], a[:-1, 1] - a[:-1, 0]).sum(0); i0, i1, j0, j1 = bloc; v = N.P; gn = np.cross(v[i0 + 1, j0] - v[i0, j0], v[i0, j0 + 1] - v[i0, j0]) * (-1 if N.ret else 1); b.ret = float(g @ gn) < 0; return b
def bague_trou(noeud, ile, N, bloc, C, fin, rangs=2, fond=None, carte=None, souple=None, direct=False, **k):
    """bouche le bloc de mailles (i0, i1, j0, j1) retire de la nappe N par une couronne qui va jusqu'au contour ferme C (points 3D, meme nombre que le tour du bloc, ou fonction du nombre ; direct : fonction de la place (p, q) des points du tour, sans recherche du meilleur depart). fond : deuxieme contour (paroi du trou). carte = (vers, de) : la couronne reste sur la surface decrite par cette carte. souple = (k0, k1) : raccord tangent a la nappe et au plan du contour."""
    i0, i1, j0, j1 = bloc; P = N.P; ij, pq = tour_bloc(bloc); T_ = P[ij[:, 0], ij[:, 1]]; n = len(T_)
    if direct: E = np.asarray(C(pq, T_), float); F_ = None if fond is None else np.asarray(fond(pq, T_), float)
    else:
        C = C(n) if callable(C) else np.asarray(C, float); assert len(C) == n, (len(C), n)
        best = min(((np.linalg.norm(np.roll(E, -k_, 0) - T_, axis=1) ** 2).sum(), k_, s_) for s_, E in ((1, C), (-1, C[::-1])) for k_ in range(n)); tourne = lambda X: np.roll(X if best[2] == 1 else X[::-1], -best[1], 0); E = tourne(C); F_ = None if fond is None else tourne(fond(n) if callable(fond) else np.asarray(fond, float))
    t = np.arange(rangs + 1) / rangs
    if souple is not None:
        u, v = N.U[ij[:, 0]], N.V[ij[:, 1]]; uc, vc = (N.U[i0] + N.U[i1]) / 2, (N.V[j0] + N.V[j1]) / 2; e = .03; uu, vv = u + (uc - u) * e, v + (vc - v) * e; o = np.argsort(uu, kind="stable"); w = np.argsort(vv, kind="stable"); X = N.f(uu[o], vv[w]); io, iw = np.empty(n, int), np.empty(n, int); io[o] = np.arange(n); iw[w] = np.arange(n); tt = unit(X[io, iw] - T_); c0 = E.mean(0); nr = unit(np.cross(np.roll(E, -1, 0) - E, E - c0).sum(0)); r = E - c0; r = unit(r - (r @ nr)[:, None] * nr); l = np.linalg.norm(E - T_, axis=1)[:, None]; k0, k1 = souple
        L = [T_ * (2 * x ** 3 - 3 * x ** 2 + 1) + l * k0 * tt * (x ** 3 - 2 * x ** 2 + x) + E * (3 * x ** 2 - 2 * x ** 3) - l * k1 * r * (x ** 3 - x ** 2) for x in t]
    elif carte is not None: a, b = carte[0](T_), carte[0](E); L = [T_] + [carte[1](a + (b - a) * x) for x in t[1:-1]] + [E]
    else: L = [T_ + (E - T_) * x for x in t]
    if F_ is not None: L.append(F_)
    G = np.array(L); G = np.concatenate([G, G[:, :1]], 1); q = grille(noeud, ile, np.moveaxis(G, 0, 1), fin, du=True, dv=True, ku=k.pop("ku", 4), kv=k.pop("kv", 2), boucle=True, **k); uw, vw = np.r_[N.U[ij[:, 0]], N.U[ij[0, 0]]], np.r_[N.V[ij[:, 1]], N.V[ij[0, 1]]]
    def f(U, V, f0=q.f):
        U, V = np.asarray(U, float), np.asarray(V, float); S_ = f0(U, V); c = np.clip(1 - V, 0, 1)[None, :, None]
        if c.any(): t_ = np.arange(n + 1); S_ = S_ + (paires(N.f, np.interp(U, t_, uw), np.interp(U, t_, vw))[:, None] - f0(U, np.array([0.]))) * c
        return S_
    q.f = f; a = q.P; g = np.cross(a[1:, 0] - a[:-1, 0], a[:-1, 1] - a[:-1, 0]).sum(0); v = N.P; gn = np.cross(v[i0 + 1, j0] - v[i0, j0], v[i0, j0 + 1] - v[i0, j0]) * (-1 if N.ret else 1); q.ret = float(g @ gn) < 0; return q

# ---------------------------------------------------------------- versions rapides, sur la table
def _bissec(f, val, lo, hi, n=34):
    """f decroissante ; vectorise"""
    lo, hi = np.full(val.shape, lo, float), np.full(val.shape, hi, float)
    for _ in range(n): m = .5 * (lo + hi); g = f(m) > val; lo, hi = np.where(g, m, lo), np.where(g, hi, m)
    return .5 * (lo + hi)
def s_y(y, a, c): y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return c * _bissec(lambda s: peau(c * s, a, 0)[..., 1], y, 0, 79.0)
def s_x(x, a): x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); c = np.where(x < 0, -1, 1); return c * _bissec(lambda s: -np.abs(peau(c * s, a, 0)[..., 0]), -np.abs(x), 0, 36)
def x_peau(y, a, c, d): y, a, d = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float), np.asarray(d, float)); s = _bissec(lambda s: peau(c * s, a, d)[..., 1], y, 0, 79.0); return np.abs(peau(c * s, a, d)[..., 0])
def y_peau(x, a, d): x, a, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float), np.asarray(d, float)); s = _bissec(lambda s: -np.abs(peau(s, a, d)[..., 0]), -np.abs(x), 0, 36); return peau(s, a, d)[..., 1]
