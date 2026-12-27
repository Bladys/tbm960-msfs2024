# -*- coding: utf-8 -*-
"""parois.py : lignes communes (cretes des montants, bord du bloc de plafond, limites) et outils des couronnes de vitres."""
from noyau import *
DG = 2.30                                             # epaisseur garniture + structure : 26,12 - 2,30 = 23,82 po, soit la largeur officielle de 1,21 m
A_AR, A_BR, A_PLAF_AR, A_AV = -152.4, -156.5, -168.5, -112.2        # bord arriere net des parois ; couture avec la bande haute au-dessus du premier hublot ; bord arriere du plafond et de cette bande ; bord avant des parois laterales, cache par la planche
Y_BANDE = 27.6                                        # bas de la bande haute : le hublot de cabine monte a 27,2
CB = .01798                                           # fleche du panneau superieur : a' = a + CB x^2
T8 = math.tan(math.radians(36.8)); LIS2 = .098        # le bloc creme depasse de 2 mm devant la tole noire
y_limite = lambda a: lin(a, [(-160, 10.35), (-150, 10.35), (-135.5, 10.45), (-133.5, 10.38), (-131.5, 9.98), (-124.7, 8.8), (-116.6, 7.8), (-112.2, 7.2), (-95, 5.0)])      # limite clair / beige du poste
d_limite = lambda a: pch(a, [(-160, -2.3), (-150, -2.3), (-127, -2.3), (-124, -2.40), (-121, -2.62), (-118.5, -2.88), (-117, -3.02), (-112.2, -3.10)])      # la garniture s'epaissit un peu devant ; son bord passe derriere la joue de la casquette (photos D et A)
lis = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
_AX = PchipInterpolator(*np.array([(-130.806, 30.031), (-130.4, 29.80), (-130.0, 29.72), (-129.4, 29.72), (-128.8, 29.82), (-128.2, 30.0), (-127.2, 30.30), (-125.5, 30.82), (-123.6, 31.36), (-122.0, 31.7), (-119, 32.2)]).T)
def y_axe(ap):
    """hauteur du plafond sur l'axe, selon a' : arriere plat (32,45, soit 1,22 m au-dessus du plancher), raccord, plan incline du panneau superieur, menton, bandeau du pare-brise"""
    ap = np.asarray(ap, float); y = np.full(ap.shape, 32.45); y = np.where(ap > -136.5, 32.45 - .908 * ((ap + 136.5) / 3.67) ** 2, y); y = np.where(ap > -132.83, 30.209 - LIS2 - (ap + 130.913) * T8, y); return np.where(ap > -130.806, _AX(np.clip(ap, -130.806, -119)), y)
c_axe = lambda ap: np.interp(ap, [-136.5, -132.83], [.0080, .00883])
def y_bloc(x, a): x = np.asarray(x, float); ap = np.asarray(a, float) + CB * x * x; return y_axe(ap) - c_axe(ap) * x * x
def bloc(x, ap): x, ap = np.broadcast_arrays(np.asarray(x, float), np.asarray(ap, float)); return np.stack([x, y_axe(ap) - c_axe(ap) * x * x, ap - CB * x * x], -1)
x_cote = lambda a: pch(a, [(-170, 10.0), (-160, 10.6), (-150, 11.4), (-140, 12.5), (-135.7, 12.85), (-131.8, 13.0), (-128, 13.0)])
def bord_bloc(n=60):
    """bord visible du bloc de plafond, cote gauche (x > 0) : de l'axe, devant, au coin arrondi, puis vers l'arriere ; points 3D"""
    r = 1.7; ap0 = -129.0; X = 13.0; w = np.linspace(0, math.pi / 2, 14); x = np.r_[np.linspace(0, X - r, 30)[:-1], X - r + r * np.sin(w)]; ap = np.r_[np.full(29, ap0), ap0 - r + r * np.cos(w)]; P = bloc(x, ap); a = np.linspace(P[-1, 2] - .6, A_PLAF_AR, 40); xx = x_cote(a); return np.r_[P, np.stack([xx, y_bloc(xx, a), a], 1)]
class Ligne:
    """courbe 3D commune a plusieurs nappes ; t de 0 a 1 ; sad(t) : la meme en (s, a, d)"""
    def __init__(self, P, casse=(), droit=False): self.c = Courbe(P, casse, droit=droit); self.P = np.asarray(P, float)
    def __call__(self, t): return self.c(t)
    def part(self, t0, t1): L = Ligne.__new__(Ligne); L.c = lambda t, f=self.c: f(t0 + (t1 - t0) * np.asarray(t, float)); return L
    def mir(self): L = Ligne.__new__(Ligne); L.c = lambda t, f=self.c: f(t) * [-1, 1, 1]; return L
    def inv(self): return self.part(1, 0)
    def de(self, val, axe=2): t = np.linspace(0, 1, 2001); return float(t[np.abs(self.c(t)[:, axe] - val).argmin()])
class Boucle:
    """contour ferme dans la carte (s, a), coins reperes : param U = numero d'arc + fraction"""
    def __init__(self, C, coins, lisse=.6, sens=None):
        C = np.asarray(C, float); C = C[np.r_[True, np.linalg.norm(np.diff(C, axis=0), axis=1) > 1e-6]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[C, C[:1]], axis=0), axis=1))]; L = l[-1]; q = np.linspace(0, L, 2401)[:-1]; D = np.stack([np.interp(q, l, np.r_[C[:, k], C[0, k]]) for k in (0, 1)], 1); w = int(round(lisse / (L / 2400)))
        if w > 1: g = np.exp(-.5 * (np.arange(-3 * w, 3 * w + 1) / w) ** 2); g /= g.sum(); D = np.stack([np.convolve(np.r_[D[-3 * w:, k], D[:, k], D[:3 * w, k]], g, "valid") for k in (0, 1)], 1)
        self.D, self.L, self.n = D, L, len(D); i = [int(np.linalg.norm(D - np.asarray(c, float), axis=1).argmin()) for c in coins]; self.sens = sens or (1 if sum(((i[(k + 1) % len(i)] - i[k]) % self.n) for k in range(len(i))) == self.n else -1); self.i = i; t = unit(np.roll(D, -1, 0) - np.roll(D, 1, 0)); A = .5 * float((D[:, 0] * np.roll(D[:, 1], -1) - np.roll(D[:, 0], -1) * D[:, 1]).sum()); self.W = np.stack([t[:, 1], -t[:, 0]], 1) * np.sign(A); an = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); an = np.abs(np.convolve(np.r_[an[-9:] - (an[-1] - an[0]) * 0, an, an[:9]], np.ones(1), "valid")[9:-9] * 0 + np.gradient(an)); an = np.minimum(an, .2); self.poids = 1.0 / self.n + an * .30 / math.pi; self.g = []
        for k in range(len(i)):
            d = ((i[(k + 1) % len(i)] - i[k]) * self.sens) % self.n or self.n; j = (i[k] + self.sens * np.arange(d + 1)) % self.n; c = np.r_[0, np.cumsum(.5 * (self.poids[j][1:] + self.poids[j][:-1]))]; self.g.append((c / c[-1], np.arange(d + 1) / d))
    def idx(self, U):
        U = np.asarray(U, float); m = len(self.i); k = np.floor(U).astype(int); f = U - k; k = k % m; f = np.array([np.interp(ff, *self.g[kk]) for ff, kk in zip(np.ravel(f), np.ravel(k))]).reshape(np.shape(U)); a = np.array(self.i)[k]; b = np.array(self.i)[(k + 1) % m]; d = ((b - a) * self.sens) % self.n; d = np.where(d == 0, self.n, d); return a + self.sens * d * f
    def frac(self, U):
        """numero d'arc + fraction de LONGUEUR (les stations sont serrees dans les courbes)"""
        U = np.asarray(U, float); m = len(self.i); k = np.floor(U).astype(int); return k + np.array([np.interp(ff, *self.g[kk % m]) for ff, kk in zip(np.ravel(U - k), np.ravel(k))]).reshape(U.shape)
    def __call__(self, U, e=0.0):
        x = self.idx(U); i = np.floor(x).astype(int); f = (x - i)[:, None]; P = self.D[i % self.n] * (1 - f) + self.D[(i + 1) % self.n] * f; W = unit(self.W[i % self.n] * (1 - f) + self.W[(i + 1) % self.n] * f); e = np.broadcast_to(np.asarray(e, float), (len(P),)); return P + e[:, None] * W
class Tour:
    """bord exterieur d'une couronne : une Ligne par arc"""
    def __init__(self, L): self.L = L; self.c = {}
    def __call__(self, U):
        k = tuple(np.round(U, 9)); 
        if k in self.c: return self.c[k]
        U = np.asarray(U, float); m = len(self.L); i = np.floor(U).astype(int); f = U - i; e = i >= m; i = np.where(e, m - 1, i); f = np.where(e, 1.0, f); o = np.zeros((len(U), 3))
        for j in range(m):
            g = i == j
            if g.any(): o[g] = self.L[j](f[g])
        self.c[k] = sad(o); return self.c[k]
def table_u(U, T_): q = np.array(sorted(T_), float); return PchipInterpolator(q[:, 0], q[:, 1])(np.clip(U, q[0, 0], q[-1, 0]))
def sections(X, V, casse=(), expo=.75):
    """chaque section (rangs X[i], n points) a son propre serrage, tire de ses longueurs : ni boucle ni depassement quand deux rangs se rapprochent. V en numeros de rang ; angles vifs aux rangs casse"""
    from scipy.interpolate import CubicSpline
    X = np.asarray(X, float); V = np.asarray(V, float); m, n = X.shape[:2]; d = np.maximum(np.linalg.norm(np.diff(X, axis=1), axis=2), 1e-5) ** expo; T = np.c_[np.zeros(m), np.cumsum(d, axis=1)]; j = np.clip(np.floor(V + 1e-12).astype(int), 0, n - 2); x = T[:, j] + (V - j) * (T[:, j + 1] - T[:, j]); o = np.zeros((m, len(V), X.shape[2])); B = sorted({0, n - 1} | {c for c in casse if 0 < c < n - 1}); k = np.clip(np.searchsorted(B, V, "right") - 1, 0, len(B) - 2)
    for q in range(len(B) - 1):
        g = np.nonzero(k == q)[0]; a, b = B[q], B[q + 1]
        if not len(g): continue
        if b - a == 1: w = V[g] - a; o[:, g] = X[:, a, None] * (1 - w)[None, :, None] + X[:, b, None] * w[None, :, None]; continue
        for i in range(m): o[i, g] = CubicSpline(T[i, a:b + 1], X[i, a:b + 1], bc_type="natural")(x[i, g])
    return o
def anneau(noeud, ile, B, R, prof, champ, U, V, fin, dv=None, courbe=None, **k):
    """couronne autour d'une ouverture. prof(U) -> rangs [(e, d)] comptes depuis le contour B ; puis `champ` rangs jusqu'au bord R (Tour). V : numeros de rang."""
    def f(U_, V_):
        U_ = np.asarray(U_, float); V_ = np.asarray(V_, float); X = [np.c_[B(U_, e) if np.ndim(e) < 2 else e, np.broadcast_to(np.asarray(d, float), len(U_))] for e, d in prof(U_)]; Z = R(U_) if champ else None; a = X[-1]
        for j in range(1, champ + 1): t = j / champ; q = a * (1 - t) + Z * t; q = q if courbe is None else courbe(U_, t, a, Z, q); X.append(q if j < champ else Z)
        return peau(*np.moveaxis(sections(np.stack(X, 1), V_, dv or ()), -1, 0))
    return Nappe(noeud, ile, f, U, V, fin, **k)
def arcs(n): return np.r_[np.concatenate([i + np.arange(m) / m for i, m in enumerate(n)]), float(len(n))]
sP = lambda P: sa(np.asarray(P, float))
