# -*- coding: utf-8 -*-
"""details.py : petites pieces posees sur les garnitures (fentes de desembuage, poignee moulee, reperes des verrous, grilles, prises, vis, surpiqures) et places des etiquettes."""
from petits import *
import noyau, lit_photo as LP
K = 5000 / 1500; ET = {}
def tris_h(N): return np.concatenate([(lambda v, f: np.concatenate([v[f[:, [0, 1, 2]]], v[f[:, [0, 2, 3]]]]))(*n.maille(True)) for n in N])
class Src:
    """garnitures ou l'on pose une piece : b = forme basse, h = vraie surface (forme haute)"""
    def __init__(self, N): self.N = [n for n in N if not getattr(n, "haut_seul", False)]; self._b = self._h = None
    @property
    def b(self): self._b = tris_de(self.N) if self._b is None else self._b; return self._b
    @property
    def h(self): self._h = tris_h(self.N) if self._h is None else self._h; return self._h
def T_(*k, ile=None): return Src([n for n in noyau.NAPPES if n.noeud in k and (ile is None or n.ile.startswith(ile))])
def pix(T, *uv): o, d = LP.rayon("D", [(x * K, y * K) for x, y in uv]); return [touche(T.h if isinstance(T, Src) else T, o, q) for q in d]
class Sol:
    """hauteur (mm, suivant Z du repere M) de la surface T sous des points (x, y) en mm"""
    def __init__(self, T, M, r=170, z0=-45, z1=14):
        if isinstance(T, Src): self.h = Sol(T.h, M, r, z0, z1); T = T.b
        Q = ap(np.linalg.inv(M), T.reshape(-1, 3)).reshape(-1, 3, 3); g = (Q[..., 0].min(1) < r) & (Q[..., 0].max(1) > -r) & (Q[..., 1].min(1) < r) & (Q[..., 1].max(1) > -r) & (Q[..., 2].min(1) < z1) & (Q[..., 2].max(1) > z0); self.Q = Q[g]; self.M = M; a, b, c = (self.Q[:, i, :2] for i in range(3)); self.d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); g = np.abs(self.d) > 1e-6; self.Q, self.d = self.Q[g], self.d[g]; self.z0, self.z1 = z0, z1
    def __call__(self, xy):
        xy = np.asarray(xy, float); h = xy.shape[:-1]; p = xy.reshape(-1, 2)[:, None]; a, b, c = (self.Q[None, :, i] for i in range(3)); u = ((p[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (p[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])) / self.d; v = ((b[..., 0] - a[..., 0]) * (p[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (p[..., 0] - a[..., 0])) / self.d; z = a[..., 2] + u * (b[..., 2] - a[..., 2]) + v * (c[..., 2] - a[..., 2]); ok = (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (z < self.z1) & (z > self.z0); r = np.where(ok, z, -1e9).max(1); m = r < -1e8
        if m.any(): q = np.nonzero(~m)[0]; r[m] = r[q[((p[m] - p[q, 0][None]) ** 2).sum(2).argmin(1)]] if len(q) else 0; self.manque = int(m.sum())
        return r.reshape(h)
    def ecart(self, xy): z = self(xy); return float(z.max() - z.min())
def quad_(P, r, nc=3):
    """quadrilatere convexe a coins ronds (mm) : C(U, e) ; stations entieres ; e vers l'exterieur"""
    P = np.asarray(P, float); A = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(4)); P = P if A > 0 else P[::-1]; c, w = [], []; r = [r] * 4 if np.ndim(r) == 0 else r
    for i in range(4): p, q, s = P[i - 1], P[i], P[(i + 1) % 4]; u, v = unit(q - p), unit(s - q); a, b = np.array([u[1], -u[0]]), np.array([v[1], -v[0]]); c.append(q - r[i] * (a + b) / (1 + a @ b)); t = math.atan2(a[1], a[0]); w.append((t, t + (math.atan2(b[1], b[0]) - t) % (2 * math.pi)))
    N = 4 * (nc + 1)
    def C(U, e=0.0):
        U = np.asarray(U, float) % N; k = (U // (nc + 1)).astype(int); f = U - k * (nc + 1); o = np.zeros((len(U), 2)); pt = lambda i, t: np.stack([c[i][0] + (r[i] + e) * np.cos(t), c[i][1] + (r[i] + e) * np.sin(t)], -1)
        for i in range(4): g = k == i; a = pt(i, w[i][0] + (w[i][1] - w[i][0]) * np.minimum(f[g] / nc, 1)); b = pt((i + 1) % 4, np.full(g.sum(), w[(i + 1) % 4][0])); t = np.clip(f[g] - nc, 0, 1)[:, None]; o[g] = a * (1 - t) + b * t
        return o
    return C, N
def stade(L, r, nc=6):
    """piste : longueur L suivant x, demi-largeur r ; station 0 au bout"""
    N = 2 * (nc + 1); h = nc // 2
    def C(U, e=0.0):
        U = (np.asarray(U, float) + h) % N; k = U >= nc + 1; f = np.where(k, U - nc - 1, U); s = np.where(k, -1.0, 1.0); t = -math.pi / 2 + math.pi * np.minimum(f / nc, 1); x = (L / 2 - r) + (r + e) * np.cos(t); y = (r + e) * np.sin(t); w = np.clip(f - nc, 0, 1); x = x * (1 - w) + -(L / 2 - r) * w; return np.stack([s * x, s * y], -1)
    return C, N
def rond(r, n=24): return (lambda U, e=0.0: np.stack([(r + e) * np.cos(np.asarray(U, float) * 2 * math.pi / n), (r + e) * np.sin(np.asarray(U, float) * 2 * math.pi / n)], -1)), n
def applique(noeud, ile, S, CN, prof, fin, casse=(), module=None, ku=3, kv=3, z=None, plan=None, **k):
    """piece posee sur la garniture : prof = [(e, h)] du bord vers le milieu, en mm ; module(xy, h) -> h"""
    C, N = CN; p = np.asarray(prof, float); t = np.r_[0, np.cumsum(np.maximum(np.hypot(*np.diff(p, axis=0).T), 1e-6))]; B = sorted({0, len(p) - 1} | set(casse)); M = S.M
    def f(U, V, S=S):
        q = Grille._inter(t, B, False, p, np.asarray(V, float)); xy = np.stack([C(U, e) for e in q[:, 0]], 1); h = np.broadcast_to(q[None, :, 1], xy.shape[:2]); h = h if module is None else module(xy, h)
        if plan is not None: zs = S(xy); return ap(M, np.concatenate([xy, (zs * (1 - h) + plan(xy) * h - .15 * (h <= 0))[..., None]], -1))      # h = part du plan (0 : sur la garniture, 1 : sur le plan)
        return ap(M, np.concatenate([xy, ((S(xy) if z is None else z) + h)[..., None]], -1))
    n = Nappe(noeud, ile, f, np.arange(N + 1), np.arange(len(p)), fin, None, ku=ku, kv=kv, boucle=True, **k); n.f_haut = lambda U, V: f(U, V, getattr(S, "h", S)); oriente(n, lambda Q: np.broadcast_to(M[:3, 2], Q.shape)); return n
def dessus(noeud, ile, S, CN, e, h, fin, m=1, module=None, ku=3, kv=2, bombe=0.0, z=None, plan=None, **k):
    """fond ou dessus d'un contour : bandes entre ses deux moities"""
    C, N = CN; M = S.M
    def f(U, V, S=S):
        A, B = C(U, e), C(-np.asarray(U, float), e); w = np.asarray(V, float)[None, :, None] / m; xy = A[:, None] * (1 - w) + B[:, None] * w; hh = h + bombe * (4 * w * (1 - w))[..., 0]; hh = np.broadcast_to(hh, xy.shape[:2]); hh = hh if module is None else module(xy, hh); return ap(M, np.concatenate([xy, ((plan(xy) if plan is not None else S(xy) if z is None else z) + hh)[..., None]], -1))
    n = Nappe(noeud, ile, f, np.arange(N // 2 + 1), np.arange(m + 1), fin, None, ku=ku, kv=kv, **k); n.f_haut = lambda U, V: f(U, V, getattr(S, "h", S)); oriente(n, lambda Q: np.broadcast_to(M[:3, 2], Q.shape)); return n
# ---------------------------------------------------------------- fentes de desembuage des glaces
def fente(noeud, T, a, b, r=8.0):
    (P0, n0), (P1, n1) = pix(T, a, b); M = mm((P0 + P1) / 2, unit(n0 + n1), P1 - P0); L = np.linalg.norm(P1 - P0) / MM; S = Sol(T, M); CN = stade(L, r); applique(noeud, "fente", S, CN, [(0, -.15), (-.5, 1.1), (-1.9, 2.1), (-4.2, 2.1), (-5.2, 1.6)], "creme", casse=()); applique(noeud, "fente_bord", S, CN, [(-5.2, 1.6), (-5.6, .25)], "noir_mat", casse=(0, 1), kv=1); dessus(noeud, "fente_fond", S, CN, -5.6, .25, "noir_mat", kv=1); return L, S.ecart(CN[0](np.arange(CN[1])))
# ---------------------------------------------------------------- poignee moulee du montant droit
def poignee_moulee():
    T = T_("COQ_PAROI_D", "COQ_PLAFOND"); q = pix(T, (1229, 350), (1267, 355), (1241, 420), (1213, 414)); P = np.array([a[0] for a in q]); n = unit(sum(a[1] for a in q)); M = mm(P.mean(0), n, P[0] + P[3] - P[1] - P[2]); S = Sol(T, M); lo = ap(np.linalg.inv(M), P)[:, :2]; CN = quad_(lo, 9.0, 3); g = np.stack(np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-1, 1, 15)), -1).reshape(-1, 2); bi = ((1 - g[:, :1]) * (1 - g[:, 1:]) * lo[0] + (1 + g[:, :1]) * (1 - g[:, 1:]) * lo[1] + (1 + g[:, :1]) * (1 + g[:, 1:]) * lo[2] + (1 - g[:, :1]) * (1 + g[:, 1:]) * lo[3]) / 4; z = S(bi); A_ = np.c_[np.ones(len(bi)), bi]; c = np.linalg.lstsq(A_, z, rcond=None)[0]; c[0] += (z - A_ @ c).max() + 1.6; plan = lambda xy: c[0] + c[1] * xy[..., 0] + c[2] * xy[..., 1]
    applique("COQ_PAROI_D", "poignee_moulee", S, CN, [(5.0, 0), (3.0, .10), (.8, .52), (-2.0, .90), (-6.5, 1.0)], "creme", plan=plan); dessus("COQ_PAROI_D", "poignee_moulee_dessus", S, CN, -6.5, 0, "creme", 2, plan=plan); print("hauteur au bord", (plan(lo) - S(lo)).round(1), end=" "); return lo.round(1).tolist()
# ---------------------------------------------------------------- reperes de verrouillage : trou dans la garniture, bord en demi-lune, reglette verte et rouge
def nap(noeud, ile): return next(n for n in noyau.NAPPES if n.noeud == noeud and n.ile == ile)
def cellule(N, P):
    """maille basse de la nappe la plus proche de P, hors trous"""
    Q = (N.P[1:, 1:] + N.P[:-1, 1:] + N.P[1:, :-1] + N.P[:-1, :-1]) / 4; d = np.linalg.norm(Q - P, axis=2)
    for i0, i1, j0, j1 in N.trous: d[i0:i1, j0:j1] = 1e9
    return np.unravel_index(d.argmin(), d.shape)
def repere_verrou(k, N, P, n, dehors, fin):
    M = mm(P, n, dehors); S = Sol(Src([N]), M); i, j = cellule(N, P); bl = (int(i), int(i) + 1, int(j), int(j) + 1); Mi = np.linalg.inv(M); cel = ap(Mi, N.P[[i, i + 1, i + 1, i], [j, j, j + 1, j + 1]])[:, :2]
    def C(pq, T_, h=None): q = ap(Mi, T_)[:, :2]; q = q - q.mean(0); s = np.stack([np.where(q @ ex > 0, 1.0, -1.0), np.where(q @ ey > 0, 1.0, -1.0)], 1); assert len(np.unique(s, axis=0)) == 4, s; xy = s * [2.9, 3.9]; return ap(M, np.c_[xy, S(xy) if h is None else S(xy) + h])
    q = cel - cel.mean(0); ex, ey = np.array([1.0, 0]), np.array([0, 1.0]); s = np.stack([q @ ex > 0, q @ ey > 0], 1)
    if len(np.unique(s, axis=0)) < 4: t = math.radians(45); ex, ey = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    N.trous.append(bl); bague_trou(N.noeud, "verrou%d_trou" % k, N, bl, C, fin, 2, lambda pq, T_: C(pq, T_, -2.4), carte=(sad, lambda q: peau(q[:, 0], q[:, 1], q[:, 2])), direct=True)
    CN = quad_([(2.5, -3.5), (2.5, 3.5), (-2.5, 3.5), (-2.5, -3.5)], 2.3, 2); up = np.linalg.solve(M[:3, :3], [0, 1.0, 0])[:2]; up = unit(up); cap = lambda xy, h: np.where(h > 0, h * (.55 + 1.9 * lis((xy @ up + 1.0) / 5.0)), h); applique(N.noeud, "verrou%d_bord" % k, S, CN, [(2.7, -.1), (2.2, .7), (1.1, 1.15), (.1, 1.0), (0, -1.9)], fin, casse=(3,), module=cap, ku=2, kv=2)
    z = min(float(S(np.array([[x, y]]))[0]) for x in (-10, -5, 0, 5, 10) for y in (-4, 4)) - 1.0; z = max(min(z, -1.8), -3.2); nd = "POR_012_%02d" % k; g = np.array([[(x, y, z) for y in (-4.4, 4.4)] for x in (-3.4, 3.3, 10.0)]); R_ = grille(nd, "reglette", ap(M, g), lambda u, v: np.where(u < 1, "vert_repere", "rouge"), du=True, dv=True, ku=1, kv=1, ech=1.6); oriente(R_, lambda Q: np.broadcast_to(n, Q.shape)); PV[nd] = dict(axe=-unit(M[:3, 0]), pivot=ap(M, [[0, 0, z]])[0], course=6.6); return dict(k=k, P=P.round(2).tolist(), cellule=bl, z=round(z, 2))
PV = {}
def reperes():
    T = T_("POR_013", ile=("vp", "flanc_p", "fente")); vp, fl = nap("POR_013", "vp"), nap("POR_013", "flanc_p"); c1 = lambda x, y: (100 + x / 5.625, 220 + y / 5.625); c2 = lambda x, y: (240 + (x - 905) / 4.09, 440 + y / 4.09); L = [("AV", *pix(T_("POR_013"), c2(1150, 325))[0], .3825), ("HAUT", *pix(T_("POR_013"), c1(425, 553))[0], .7245)]; o = []; E = []
    def cale(P, e):      # pose la piece a e pouces du bord de la porte, au droit de P ; rend aussi la direction du bord (la reglette coulisse le long du bord)
        q = sad(P); u = np.linspace(0, 7, 7001); r = B_PP(u, 0); i = int(np.linalg.norm(r - q[:2], axis=1).argmin()); q2 = B_PP(u[i:i + 1], e)[0]; N_ = norm_peau(q2[0], q2[1]); P, n = touche(T.h, peau(q2[0], q2[1], q[2]) - N_ * 5, N_); w = B_PP(u[[max(i - 40, 0), min(i + 40, 7000)]], 0); t = peau(w[1, 0], w[1, 1], q[2]) - peau(w[0, 0], w[0, 1], q[2]); E.append((round(float(np.linalg.norm(r[i] - q[:2])), 2), round(float(u[i]), 3))); return P, n, unit(t - (t @ n) * n)
    for k, (nom, P, n, u) in enumerate(L): P, n, t = cale(P, -.98); o.append((nom, repere_verrou(k + 1, vp, P, n, t, "creme")))
    q = B_PP(np.array([2.445]), -1.98)[0]; X = peau(q[0], q[1], -2.0); P, n = touche(T.h, X - norm_peau(q[0], q[1]) * 6, norm_peau(q[0], q[1])); P, n, t = cale(P, -1.98); o.append(("AR", repere_verrou(3, vp, P, n, t, "creme")))
    P, n = touche(T.h, np.array([15, 5.6, -135.6]), np.array([1.0, 0, 0])); o.append(("BAS", repere_verrou(4, fl, P, n, np.array([0, 0, 1.0]), "beige"))); print("reperes", o, "distance au bord (po) et place", E); CP.update(PV)
# ---------------------------------------------------------------- grilles rondes des chants, prises, vis
def tore(noeud, ile, S, r, h, w, fin, n=40, haut=True, z=None):
    S = getattr(S, "h", S); a = np.linspace(0, 2 * math.pi, n + 1); b = np.radians([0, 60, 120, 180]); V = []
    for t in a: xy = np.stack([(r + w * np.cos(b)) * math.cos(t), (r + w * np.cos(b)) * math.sin(t)], 1); V.append(ap(S.M, np.c_[xy, (S(xy) if z is None else z) + h + w * np.sin(b)]))
    m = len(b); Q = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)]; return Brut(noeud, ile, np.concatenate(V), sens_(np.concatenate(V), Q, S.M[:3, 2]), fin, haut)
def sens_(V, Q, z): Q = np.asarray(Q); g = np.cross(V[Q[:, 1]] - V[Q[:, 0]], V[Q[:, 2]] - V[Q[:, 0]]).sum(0); return Q if g @ z > 0 else Q[:, ::-1]
def grille_ronde(noeud, T, P, n0, r=29.0):
    """grille plate sur son bossage ; P : centre approche, n0 : direction d'ou on la regarde"""
    n0 = unit(n0); P, n = touche(T.h, np.asarray(P, float) + n0 * 3, -n0); M = mm(P, n, (0, 1, 0)); S = Sol(T, M); g = np.linspace(-1, 1, 21) * r; X, Y = np.meshgrid(g, g); q = np.stack([X, Y], -1)[X ** 2 + Y ** 2 < (r + .1) ** 2]; z = S.h(q); A = np.c_[np.ones(len(q)), q]; c = np.linalg.lstsq(A, z, rcond=None)[0]; n = unit(n - (M[:3, 0] * c[1] + M[:3, 1] * c[2]) / MM); M = mm(P, n, (0, 1, 0)); S = Sol(T, M); z = S.h(q); z0 = float(z.max()) + .4; CN = rond(r, 24)
    applique(noeud, "grille_jupe", S, CN, [(0, 0), (0, 1)], "noir_satin", kv=1, plan=lambda xy: np.full(xy.shape[:-1], z0)); applique(noeud, "grille_ronde", S, CN, [(0, 0), (-.5, .5), (-3.2, .5), (-3.6, .2), (-3.6, -.5)], "noir_satin", casse=range(5), kv=1, z=z0); dessus(noeud, "grille_ronde_fond", S, CN, -3.6, -.5, "noir_mat", 3, z=z0)
    for k in np.arange(4.0, r - 4, 4.0): tore(noeud, "grille_maille%d" % k, S, k, -.5, .55, "noir_satin", z=z0)
    for t in np.arange(0, 180, 30.0): x = np.linspace(-(r - 3.6), r - 3.6, 13); c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t)); V = np.concatenate([ap(M, np.c_[np.stack([x * c - y * s_, x * s_ + y * c], 1), np.full(13, z0 + .1)]) for y in (-.5, .5)]); Q = [(i, i + 1, i + 14, i + 13) for i in range(12)]; Brut(noeud, "grille_rayon%d" % t, V, sens_(V, Q, n), "noir_satin")
    return P.round(2).tolist(), n.round(2).tolist(), round(z0 - float(z.min()), 2)
def prise(code, T, o, d, u):
    P, n = touche(T.h, np.asarray(o, float), np.asarray(d, float)); M = mm(P, n, u); S = Sol(T, M); CN = quad_([(23, -12.5), (23, 12.5), (-23, 12.5), (-23, -12.5)], 4.0, 3); z0 = float(S(CN[0](np.arange(CN[1]))).max()); applique(code, "platine", S, CN, [(0, -.2), (0, z0 + 1.1), (-.4, z0 + 1.5)], "noir_satin", casse=(0, 1, 2), kv=1, plan=None, z=0.0); dessus(code, "platine_face", S, CN, -.4, z0 + 1.5, "noir_satin", z=0.0, kv=1)
    for i, (x, r0, r1) in enumerate(((-10.5, 5.6, 3.25), (10.5, 5.0, 2.75))):
        M2 = M @ tra(x, 0, z0 + 1.5); profil(code, "canon%d" % i, [(-.1, r0 + .9), (.9, r0 + .9), (1.3, r0 + .5), (1.3, r0), (2.3, r0 - .3), (2.6, r0 - .7), (2.6, r1), (.2, r1)], M2, "chrome", 16); profil(code, "trou%d" % i, [(.2, r1), (.2, 0)], M2, "noir_mat", 16)
    return P.round(2).tolist(), round(z0, 2)
def disque_grille(n=26):
    g = np.linspace(-1, 1, n + 1); X, Y = np.meshgrid(g, g, indexing="ij"); return np.stack([X * np.sqrt(1 - Y ** 2 / 2), Y * np.sqrt(1 - X ** 2 / 2)], -1), [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]
def vis_cruci(noeud, ile, P, n, r=4.4, fin="chrome", h=.35, tourne=25.0, cuvette=None):
    """vis cruciforme dans sa cuvette, seulement dans la forme haute : cuite sur la garniture"""
    M = mm(P, n, (0, 1, 0)) @ rot("Z", tourne); D, Q = disque_grille(); X = D * r; q = np.linalg.norm(X, axis=-1) / r; a, b = np.abs(X[..., 0]) / r, np.abs(X[..., 1]) / r; bras = lambda a, b: lis((.15 - a) / .07) * lis((.62 - b) / .14); z = h + .22 * (1 - q ** 2) - .5 * lis((q - .9) / .1) * h - (h + .15) * np.maximum(bras(a, b), bras(b, a)); V = ap(M, np.c_[X.reshape(-1, 2), z.ravel()]); Brut(noeud, ile + "_tete", V, sens_(V, Q, n), fin)
    if cuvette:
        p = np.array([(cuvette, -.1), (cuvette - .4, .42), (cuvette - 1.2, .55), (cuvette - 2.0, .30), (r + .2, .06), (0.0, .04)]); w = np.linspace(0, 2 * math.pi, 41); V = np.concatenate([ap(M, np.stack([p[:, 0] * math.cos(t), p[:, 0] * math.sin(t), p[:, 1]], 1)) for t in w]); m = len(p); Q = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(40) for j in range(m - 1)]; Brut(noeud, ile + "_cuvette", V, sens_(V, Q, n), "noir_satin")
def visserie():
    T = T_("COQ_PLAFOND", ile=("bloc", "pb"))
    for k, (P, n) in enumerate(pix(T, (343.9, 149.3), (662.7, 174.5))):
        for c in (1, -1): vis_cruci("COQ_PLAFOND", "vis_menton%d%+d" % (k, c), P * [c, 1, 1], n * [c, 1, 1], cuvette=8.4, tourne=25 * c + 40 * k)
    T = T_("COQ_CAPOT_MONTANT"); X = CAP["Ph"] + (CAP["Pb"] - CAP["Ph"]) * .30; P, n = touche(T.h, X - CAP["n"] * 3, CAP["n"]); vis_cruci("COQ_CAPOT_MONTANT", "vis_capot", P, n, 4.6, "noir_mat", .3, 10, 7.0)
def couture(noeud, ile, N, v, u0, u1, pas=4.7, lon=3.3, larg=.72, h=.42):
    """surpiqure le long d'une ligne v = constante de la nappe N"""
    u = np.linspace(u0, u1, 1500); P = N.f(u, np.array([v - .02, v, v + .02])); X = P[:, 1]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))] * 25.4; t = unit(np.gradient(X, axis=0)); b = unit(P[:, 2] - P[:, 0]); n = unit(np.cross(t, b)); c = np.array([0, 6.0, -128.0]); n = n * np.sign(((c - X) * n).sum(1))[:, None]; g = np.arange(pas, l[-1] - pas, pas); f = lambda A, x: np.stack([np.interp(x, l, A[:, i]) for i in range(3)], -1); s = np.linspace(-1, 1, 7); w = np.linspace(-1, 1, 5); V, Q = [], []
    for k, x in enumerate(g):
        xs = x + s * lon / 2; C_, B_, N_ = f(X, xs), unit(f(b, xs)), unit(f(n, xs)); ep = np.sqrt(np.maximum(1 - s ** 4, 0)); la = larg / 2 * (.35 + .65 * ep); V.append((C_[:, None] + (B_[:, None] * (w[None, :, None] * la[:, None, None]) + N_[:, None] * ((h * ep)[:, None] * np.sqrt(np.maximum(1 - w ** 2, 0))[None] - .05)[..., None]) * MM).reshape(-1, 3)); Q += [(35 * k + i * 5 + j, 35 * k + (i + 1) * 5 + j, 35 * k + (i + 1) * 5 + j + 1, 35 * k + i * 5 + j + 1) for i in range(6) for j in range(4)]
    V = np.concatenate(V); Q = np.array(Q); q0 = Q[:24]; Q = Q if (np.cross(V[q0[:, 1]] - V[q0[:, 0]], V[q0[:, 2]] - V[q0[:, 0]]).sum(0) @ f(n, g[:1])[0]) > 0 else Q[:, ::-1]; Brut(noeud, ile, V, Q, "couture"); return len(g)
# ---------------------------------------------------------------- etiquettes : fonds de couleur cuits dans la garniture, lettres posees une a une
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); from gravures import largeur
def secteur(noeud, ile, S, c, r0, r1, a0, a1, h, fin, nr=5):
    a = np.radians(np.linspace(a0, a1, max(3, int(abs(a1 - a0) / 3)) + 1)); r = np.linspace(r0, r1, nr + 1); xy = np.stack([c[0] + r[None] * np.cos(a)[:, None], c[1] + r[None] * np.sin(a)[:, None]], -1); poser(noeud, ile, S, xy, h, fin)
def poser(noeud, ile, S, xy, h, fin): S = getattr(S, "h", S); m, n = xy.shape[:2]; V = ap(S.M, np.concatenate([xy, (S(xy) + h)[..., None]], -1)).reshape(-1, 3); Q = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(m - 1) for j in range(n - 1)]; return Brut(noeud, ile, V, sens_(V, Q, S.M[:3, 2]), fin)
def plan_local(S, x, y, tourne, e=1.6):
    """matrice mm -> H d'une petite etiquette posee sur la surface, x local tourne de `tourne` degres"""
    c, s = math.cos(math.radians(tourne)), math.sin(math.radians(tourne)); q = np.array([(x, y), (x + c * e, y + s * e), (x - s * e, y + c * e), (x - c * e, y - s * e), (x + s * e, y - c * e)]); z = S(q); P = ap(S.M, np.c_[q, z]); u, v = unit(P[1] - P[3]), P[2] - P[4]; n = unit(np.cross(u, v)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = u * MM, np.cross(n, u) * MM, n * MM; M[:3, 3] = P[0] + n * max(0.0, float((((P[1:] - P[0]) @ n) / MM).max())) * MM; return M
LET = []
def arc_texte(noeud, S, c, r, a, t, h, couleur, style="gras"):
    """texte en arc, lettre par lettre, centre a l'angle a, haut vers l'exterieur"""
    w = [largeur(x, h, style) * 1.12 for x in t]; x = -sum(w) / 2
    for ch, l in zip(t, w): m = x + l / 2; x += l; b = a - math.degrees(m / r); (ch != " ") and LET.append(dict(noeud=noeud, t=ch, h=h, couleur=couleur, style=style, M=plan_local(S, c[0] + r * math.cos(math.radians(b)), c[1] + r * math.sin(math.radians(b)), b - 90).tolist()))
def etiquettes_porte():
    M = mm(CP["POR_010"]["pivot"], -np.asarray(CP["POR_010"]["axe"]), (0, 0, 1)); S = Sol(Src([nap("POR_013", "flanc_p"), nap("POR_013", "vp")]), M); P = "POR_013"; c = (.4, .4)
    secteur(P, "eti_hold_r", S, c, 28, 39.6, 184, 105, .10, "rouge"); secteur(P, "eti_hold_b", S, c, 28, 39.6, 105.5, -8, .10, "rouge"); secteur(P, "eti_hold_c", S, c, 29, 38.6, 104, -7, .17, "blanc"); w = np.linspace(0, 1, 5)[:, None, None]; tr = lambda A, B, C_: (np.array(A)[None, None] * (1 - w) + (np.array(B)[None, None] * (1 - np.linspace(0, 1, 5)[None, :, None]) + np.array(C_)[None, None] * np.linspace(0, 1, 5)[None, :, None]) * w); pc = lambda r, a: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
    poser(P, "eti_hold_t", S, tr((c[0], 20.5), pc(28.4, 104), pc(28.4, 76)), .12, "rouge"); arc_texte(P, S, c, 33.6, 146, "HOLD", 6.4, "blanc"); arc_texte(P, S, c, 33.6, 50, "TO UNLOCK", 6.0, "rouge")
    d = (-118.0, 43.5); p2 = lambda r, a: (d[0] + r * math.cos(math.radians(a)), d[1] + r * math.sin(math.radians(a))); secteur(P, "eti_pull_r", S, d, 26, 40.5, 109, 64, .10, "rouge"); poser(P, "eti_pull_t", S, tr((-148.5, 75.4), p2(48, 109.5), p2(21.3, 107.5)), .10, "rouge"); secteur(P, "eti_pull_b", S, d, 26, 40.5, 64.5, -5.5, .10, "rouge"); secteur(P, "eti_pull_c", S, d, 27, 39.5, 63.5, -4.4, .17, "blanc"); arc_texte(P, S, d, 33.1, 90, "PULL", 7.0, "blanc"); arc_texte(P, S, d, 33.1, 57, "&", 6.6, "rouge"); arc_texte(P, S, d, 33.1, 24, "TURN", 6.6, "rouge")
DES = []
def plaque_C(L, H, r, nl=8, nc=3):
    """contour d'une plaque a coins ronds : station 0 au milieu du bord +x, moities symetriques haut et bas"""
    a = np.radians(np.linspace(0, 90, nc + 1)); q = [(L / 2, 0)] + [(L / 2 - r + r * math.cos(t), H / 2 - r + r * math.sin(t)) for t in a] + [(x, H / 2) for x in np.linspace(L / 2 - r, -L / 2 + r, nl + 1)[1:-1]] + [(-L / 2 + r - r * math.sin(t), H / 2 - r + r * math.cos(t)) for t in a] + [(-L / 2, 0)]; q = np.array(q); q = np.r_[q, q[-2:0:-1] * [1, -1]]; N = len(q); g = np.r_[q, q[:1]]; nx, ny = L / 2 - r, H / 2 - r
    def C(U, e=0.0): U = np.asarray(U, float) % N; p = np.stack([np.interp(U, np.arange(N + 1), g[:, i]) for i in (0, 1)], -1); c = np.stack([np.clip(p[:, 0], -nx, nx), np.clip(p[:, 1], -ny, ny)], -1); return c + (p - c) * ((r + e) / r)
    return C, N
def plaque(noeud, ile, S, L, H, r, plan, fin, ep=.25, nl=8):
    """plaque rigide posee sur la garniture : dessus sur plan(xy), jupe jusqu'a la garniture"""
    CN = plaque_C(L, H, r, nl); sous = lambda xy: np.minimum(S(xy), S.h(xy)) - .15; applique(noeud, ile + "_bord", S, CN, [(0, -1), (0, -ep), (-ep, 0)], fin, casse=(0, 1, 2), kv=1, z=0.0, module=lambda xy, h: np.where(h <= -1 + 1e-6, sous(xy), plan(xy) + h)); return dessus(noeud, ile, S, CN, -ep, 0, fin, plan=plan)
def limites():
    """plaquette n 1 (vitesses, masses, limites) : plaque noire sur l'appui de la glace pilote ; place lue sur la photo D, dessin de la page 2.9.1 du manuel"""
    N = nap("POR_013", "vp"); T = T_("POR_013", ile=("vp",)); L, H, v0 = 190.0, 39.7, 4.45; us = np.linspace(3.2, 3.95, 400); X = N.f(us, np.array([v0]))[:, 0]; k = int(np.linalg.norm(X - np.array([23.66, 10.06, -121.41]), axis=1).argmin()); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))] / MM; j = int(np.abs(l - (l[k] - L)).argmin()); A, B = X[j], X[k]
    q = N.f(np.linspace(us[j], us[k], 9), np.linspace(v0, 3.25, 5)).reshape(-1, 3); c = q.mean(0); n = np.linalg.svd(q - c)[2][2]; n = n if n[0] < 0 else -n; d = unit(B - A); d = unit(d - (d @ n) * n); y = np.cross(n, d); O = (A + B) / 2 + y * (H / 2) * MM; O = O + n * ((c - O) @ n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d * MM, y * MM, n * MM, O; S = Sol(T, M)
    g = np.stack(np.meshgrid(np.linspace(-L / 2, L / 2, 21), np.linspace(-H / 2, H / 2, 9)), -1); z = np.maximum(S(g), S.h(g)); c2 = np.polyfit(g[..., 0].ravel(), z.ravel(), 2); f = lambda x: np.polyval(c2, x); e = float((z - f(g[..., 0])).max()) + .35; P_ = lambda xy: f(np.asarray(xy)[..., 0]) + e; plaque("POR_013", "limites", S, L, H, 3.1, P_, "noir_mat")
    k_ = L / 867.0; U_ = lambda x, y: ((x - 558.5) * k_, (416.5 - y) * k_); TX = [[], [], []]; ref = [(293, 0), (565, 1), (832, 2)]
    def t_(c, x, y, t, al="gauche", w=None, h=1.62, tourne=0, style="normal"):
        u, v = U_(x, y); e_ = 1.0 if w is None else w * k_ / largeur(t, h, style); TX[c].append(dict(texte=t, x=u, y=v, h=h, style=style, couleur="blanc", align=al, etroit=round(e_, 3), tourne=tourne))
    def l_(c, q, ep=.18, boucle=False): TX[c].append(dict(ligne=[U_(*p) for p in q], ep=ep, couleur="blanc", boucle=boucle))
    arc = lambda cx, cy, r, a0, a1: [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 6)]
    l_(0, [(425, 331)] + [(289, 331)] + [(143, 331)] + arc(143, 345, 14, 270, 180) + arc(143, 488, 14, 180, 90) + [(425, 502)], .45); l_(1, [(425, 331), (705, 331)], .45); l_(1, [(425, 502), (705, 502)], .45); l_(2, [(705, 331)] + arc(974, 345, 14, 270, 360) + arc(974, 488, 14, 0, 90) + [(705, 502)], .45)
    l_(0, arc(143, 357, 14, 180, 90) + arc(277, 359, 12, 90, 0) + [(289, 331)], .32); l_(2, [(828, 331)] + arc(840, 359, 12, 180, 90) + arc(974, 357, 14, 90, 0), .32)
    t_(0, 209, 345, "FLIGHT CONDITIONS :", "centre", 94); t_(0, 208, 356.5, "DAY AND NIGHT VFR AND IFR", "centre", 127); t_(2, 906, 351, "ICING CONDITIONS ALLOWED", "centre", 128); t_(1, 545, 349, "THIS AIRPLANE MUST BE OPERATED AS A NORMAL CATEGORY AIRPLANE IN COMPLIANCE WITH THE OPERATING", "centre", 428, 1.55); t_(1, 547, 362, "LIMITATIONS STATED IN THE FORM OF PLACARDS, MARKINGS AND PILOT OPERATING HANDBOOK", "centre", 371, 1.55)
    for y, x, t, w, v, wv in ((389, 136, "INVERTED FLIGHT", 80, "PROHIBITED", 54), (400, 136, "ACROBATIC MANEUVERS", 109, "PROHIBITED", 54), (411, 136, "INTENTIONAL SPINS", 87, "PROHIBITED", 54), (422, 136, "MAXIMUM TAKEOFF WEIGHT", 123, "3454 kg / 7615 lbs", 76), (433.5, 136, "MAXIMUM LANDING WEIGHT", 122, "3225 kg / 7110 lbs", 76), (444, 136, "DESIGN LOAD FACTOR (MAXIMUM)", 151, None, 0), (455, 136, "FLAPS UP WEIGHT BELOW 2984 kg / 6579 lbs", 193, "\u2212 1.5 \u2264 n \u2264 + 3.8 g", 77), (467, 220, "ABOVE 2984 kg / 6579 lbs", 109, "\u2212 1.5 \u2264 n \u2264 + 3.5 g", 77), (480.5, 136, "FLAPS DOWN", 58, "0 \u2264 n \u2264 + 2 g", 53)):
        t_(0, x, y, t, "gauche", w)
        if v: t_(0, 443, y, v, "droite", wv); l_(0, [(x + w + 5, y + 3.2), (443 - wv - 5, y + 3.2)], .11)
    for y, x, t, w, v, wv in ((388.5, 686, "MANEUVERING SPEED VA", 112, "158 KIAS", 38), (400, 686, "MAXIMUM OPERATING SPEED VMO", 152, "266 KIAS", 38), (411, 686, "FLAPS EXTENDED MAXIMUM SPEED VFE", 175, None, 0), (422, 713, "TAKEOFF CONFIGURATION", 117, "178 KIAS", 38), (433.5, 713, "LANDING CONFIGURATION", 116, "122 KIAS", 38), (445, 685, "LANDING GEAR EXTENDED MAXIMUM SPEED VLE", 214, "178 KIAS", 38), (456, 685, "LANDING GEAR OPERATING MAXIMUM SPEED VLO", 219, None, 0), (467, 714, "UP", 11, "150 KIAS", 38), (479, 714, "DOWN", 28, "178 KIAS", 38)):
        t_(2, x, y, t, "gauche", w)
        if v: t_(2, 977, y, v, "droite", wv); l_(2, [(x + w + 4, y + 3.2), (977 - wv - 5, y + 3.2)], .11)
    l_(0, [(454, 384), (454, 486)], .15); l_(2, [(678, 384), (678, 491)], .15); TX[1].append(dict(poly=[U_(*p) for p in ((448, 431.5), (460, 431.5), (460, 427), (472, 434.5), (460, 442), (460, 437.5), (448, 437.5))], couleur="blanc"))
    l_(1, [(482, 443), (636, 416), (645.5, 416), (652, 484), (482, 484)], .40, True); l_(1, [(492, 426), (485, 441)], .11); l_(1, [(617, 406), (634, 415)], .11); l_(1, [(645, 406), (645, 415)], .11); l_(1, [(482, 486), (482, 497)], .11); l_(1, [(652, 486), (653, 497)], .11)
    t_(1, 500, 408, "3354 kg / 7394 lbs", "centre", 76); t_(1, 496, 419, "23.8%", "centre", 26); t_(1, 632, 390, "3454 kg / 7615 lbs", "centre", 76); t_(1, 607, 400.5, "34.4%", "centre", 26); t_(1, 657, 401, "34.7%", "centre", 26); t_(1, 561, 424.5, "MTOW", "centre", 27, tourne=10); t_(1, 566, 478, "MLW 3225 kg / 7110 lbs", "centre", 98); t_(1, 499, 492, "23.8%", "centre", 26); t_(1, 638, 491, "35.3%", "centre", 26)
    for c, (xr, _) in enumerate(ref):       # un dessin par colonne, dans le plan tangent a la plaque au milieu de la colonne
        x0 = U_(xr, 0)[0]; p = np.polyder(c2); m = float(np.polyval(p, x0)); w = unit(np.array([1.0, 0, m])); Mi = np.eye(4); Mi[:3, 0] = w; Mi[:3, 1] = [0, 1, 0]; Mi[:3, 2] = np.cross(w, [0, 1, 0]); Mi[:3, 3] = [x0, 0, float(f(x0)) + e]
        for t in TX[c]:
            if "ligne" in t: t["ligne"] = [[round(a - x0, 3), round(b, 3)] for a, b in t["ligne"]]
            elif "poly" in t: t["poly"] = [[round(a - x0, 3), round(b, 3)] for a, b in t["poly"]]
            else: t["x"], t["y"] = round(t["x"] - x0, 3), round(t["y"], 3)
        DES.append(dict(noeud="POR_013", M=(M @ Mi).tolist(), traces=TX[c]))
    return "coin", B.round(2).tolist(), "epaisseur visible (mm)", (P_(g) - S.h(g)).min().round(2), (P_(g) - S.h(g)).max().round(2), "fleche", round(float(f(0) - f(95)), 2)
def extincteur():
    """inscriptions de l'etiquette et cadran du manometre, d'apres la photo 07b (seul le texte lisible est repris)"""
    M, g = EX["M"], EX["mano"]; E = "DIV_004"; rc = 42.80
    def cyl(phi, z, e=0.0): c, s_ = math.cos(phi), math.sin(phi); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = (-s_, c, 0), (0, 0, 1), (c, s_, 0), ((rc + e) * c, (rc + e) * s_, z); return M @ m
    def ligne(t, x0, z, h, couleur, style="gras", etroit=1.0, serre=1.0):
        w = [largeur(x, h, style) * etroit * serre for x in t]; x = x0 - sum(w) / 2
        for ch, l in zip(t, w): m = x + l / 2; x += l; (ch != " ") and LET.append(dict(noeud=E, t=ch, h=h, couleur=couleur, style=style, etroit=etroit, M=cyl(m / rc, z, .06).tolist()))
    def bande(ile, x0, x1, z0, z1, e, fin): u = np.linspace(x0, x1, 25) / rc; v = np.linspace(z0, z1, 5); V = np.array([[((rc + e) * math.cos(a), (rc + e) * math.sin(a), b) for b in v] for a in u]); Brut(E, ile, ap(M, V.reshape(-1, 3)), sens_(ap(M, V.reshape(-1, 3)), [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(24) for j in range(4)], M[:3, 0]), fin)
    bande("eti_bloc", -16.5, 16.5, 186.5, 199.5, .10, "encre_noire"); ligne("TOTAL", 0, 193, 10.2, "blanc", "large_gras", .80); [bande("eti_filet%d" % k, x - .45, x + .45, 186, 200, .08, "rouge") for k, x in enumerate((-18.6, 18.6))]
    ligne("AIR TOTAL", 1.5, 172, 8.0, "noir", "normal", 1.25); M2 = cyl(29.0 / rc, 191, .06) @ rot("Z", 90); LET.append(dict(noeud=E, t="CE 0036", h=3.0, couleur="noir", style="normal", M=M2.tolist()))
    G = np.asarray(g, float); n = G[:3, 2]; n = unit(n); h = unit(np.array([0, 1.0, 0]) - n * n[1]); D = np.eye(4); D[:3, 0], D[:3, 1], D[:3, 2] = np.cross(h, n) * MM, h * MM, n * MM; D[:3, 3] = ap(g, np.array([0, 0, 18.4])); H0 = np.array([0, -4.2])
    sec = lambda r0, r1, a0, a1: [[float(H0[0] + r * math.cos(math.radians(a))), float(H0[1] + r * math.sin(math.radians(a)))] for r, A_ in ((r1, np.linspace(a0, a1, 7)), (r0, np.linspace(a1, a0, 7))) for a in A_]; p = lambda r, a: [float(H0[0] + r * math.cos(math.radians(a))), float(H0[1] + r * math.sin(math.radians(a)))]
    DES.append(dict(noeud=E, M=D.tolist(), traces=[dict(poly=sec(8.2, 11.0, 124, 103), couleur="rouge"), dict(poly=sec(8.2, 11.0, 103, 66), couleur=[70, 128, 62]), dict(poly=sec(8.2, 11.0, 66, 47), couleur="rouge"), dict(ligne=[p(-1.5, 97), p(9.6, 97)], ep=.55, couleur="noir"), dict(cercle=[float(H0[0]), float(H0[1]), 1.9], couleur="gris"), dict(ligne=[p(8.2, 124), p(5.6, 128)], ep=.25, couleur="noir"), dict(ligne=[p(8.2, 47), p(5.6, 43)], ep=.25, couleur="noir")]))
LIM = {}
def tout():
    print("limites", limites())
    print("fente D", fente("COQ_PAROI_D", T_("COQ_PAROI_D"), (1182.7, 537.0), (1205.5, 614.5))); c3 = lambda x, y: (250 + x / 3.2143, 520 + y / 3.2143); print("fente G", fente("POR_013", T_("POR_013"), c3(150, 163), c3(80, 341))); print("poignee", poignee_moulee()); etiquettes_porte(); reperes(); visserie()
    print("grille porte", grille_ronde("POR_013", T_("POR_013", ile=("chant_beige",)), (24.0, -3.15, -139.7), (-.09, -.5, -.86))); print("grille cadre", grille_ronde("COQ_PAROI_G", T_("COQ_PAROI_G", ile=("entourage",)), (23.95, -3.6, -140.2), (-.09, .7, .7)))
    print("prises", prise("DIV_001", T_("POR_013", ile=("flanc_p", "vide_poche")), (22.75, -1.0, -131.6), (0, 1.0, 0), (0, 0, 1)), prise("DIV_002", T_("COQ_PAROI_D", ile=("flanc_d", "bas_d")), (-22.05, -3.0, -135.2), (0, 1.0, 0), (0, 0, 1)))
    extincteur(); print("points de couture", couture("POR_013", "couture_acc", nap("POR_013", "flanc_p"), 12.7, .25, 16.6), couture("COQ_PAROI_D", "couture_acc", nap("COQ_PAROI_D", "flanc_d"), 12.7, .2, 18.6))
if __name__ == "__main__":
    import haut, bas, porte, casquette; haut.tout(); bas.tout(); porte.tout(); casquette.tout(); petits.tout() if "petits" in globals() else __import__("petits").tout(); T = T_("POR_013"); tout()
    # places des deux etiquettes en arc, lues sur la photo D
    c5 = lambda x, y: (x / 3.8308, 700 + y / 3.8298); import petits as PT
    B, nb = touche(T, *[(lambda o, d: (o, d[0]))(*LP.rayon("D", [tuple(K * v for v in c5(818, 238))]))][0]); print("bouton", B, nb); M = mm(PT.CP["POR_010"]["pivot"], -np.asarray(PT.CP["POR_010"]["axe"]), (0, 0, 1)); Mi = np.linalg.inv(M)
    f = lambda L: [None if p is None else ap(Mi, p[None])[0].round(1).tolist() for p, _ in pix(T, *[c5(*q) for q in L])]
    print("HOLD ext", f([(704, 288), (720, 225), (745, 170), (775, 130), (820, 97), (870, 83), (905, 108), (917, 150), (915, 192)])); print("HOLD int", f([(735, 292), (752, 215), (770, 180), (793, 158), (822, 172), (840, 143), (870, 145), (886, 175), (890, 190)])); print("PULL", f([(302, 238), (370, 158), (376, 182), (390, 170), (430, 145), (490, 133), (540, 150), (565, 185), (574, 235), (525, 260), (512, 215), (495, 200), (468, 190), (430, 198), (395, 212), (400, 235), (302, 238)]))
    print("bague du bouton", f([(745, 235), (888, 215), (818, 145), (810, 326)]))
