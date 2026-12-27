# -*- coding: utf-8 -*-
"""VOLET gauche du TBM 960 (groupe VOLET, decrit rentre) : corps mene par cotes_aile.section_volet entre des plans perpendiculaires a l'axe virtuel, echancrures des deux bouts, nervures de bout, plaques de bout,
parois des echancrures, doublure de la chape centrale, bande de caoutchouc du nez, points de drainage, meche.
Repere de travail (s, h, T) en MILLIMETRES : s vers l'arriere, h vers le haut, T le long de l'axe virtuel depuis G.AXE_I ; T0[k] = plan du rail k. vers_h() rend des pouces dans H."""
import math
import numpy as np
import cotes_aile as G, tolerie as T, formes as FO, atlas as AT, rubans as RB
from geo import Piece, somme, revolution, extrusion, objet, booleen, nettoie, jette, tra, rot
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

IN = 25.4
REP = np.stack([G.R_VOLET, G.H_VOLET, G.U_VOLET])                                    # lignes : s, h, T
T0 = {k: float((G.RAILS[k].O - G.AXE_I) @ G.U_VOLET) * IN for k in "ICE"}
def plan(nom): r, t = G.PLANS[nom]; return T0["I" if r is G.RAIL_I else "E"] + t    # plan de bout nomme -> T
def vers_h(Q): return G.AXE_I + np.asarray(Q, float) @ REP / IN
def dir_h(V): return np.asarray(V, float) @ REP
_TV = G.PLANS["volet_i"][1]                                                           # bout interieur du volet (-67,1 mm) : suit le karman du fuselage a 3 ou 4 mm (il est a t = -70,6 de s = 210 a 375)
VI, NI, NE, VE = T0["I"] + _TV, plan("echancrure_i"), plan("echancrure_e"), plan("volet_e")      # bouts du volet et bords des echancrures
SI, SE = G.ECHANCRURE_VOLET["I"], G.ECHANCRURE_VOLET["E"]
RI, RE = T0["I"] + 35.0, T0["E"] - 35.0                                              # faces des nervures de bout
FENTE = T0["I"] + 16.0                                                                  # [M] +-3 mm : bord de la peau du dessus, qui recouvre le chariot interieur jusqu'a la fente du rail (photo DGA)
H_RETOUR = 407.0                                                                     # [E] hauteur, sur le devant du nez, ou ce debord s'arrete (la vis du verin passe dessous, a h < 393)
# coin avant de la langue interieure, (s, t) : forme relevee sur la photo DGA (76, -8) (83,5, -24) (103, -39,5) (142, -47) (205, -52) (330, -62), poussee vers le fuselage de 0 mm au rail a 12 mm a la levre [E] : le bord du karman du modele y est plus rentre que sur la photo,
# et volet rentre une fente noire de 18 mm s'ouvrait ; elle fait maintenant 3 a 3,8 mm partout, comme sur N2PD (mesure sur references/avion.blend : karman a t = -62,1 en s = 120, -65,4 en 150, -68,8 en 180, -71,2 en 225, -70,6 de 255 a 375)
EB = -10.0 - _TV
_COIN = [(76, -8), (78, -17), (83.5, -28.5), (91, -40.5), (103, -52.5), (120, -59.1), (142, -61.6), (170, -64.7), (205, -66.9), (240, -67.1)]
EA = 40.0 if _TV > -40 else _COIN[-1][0] - G.ECHANCRURE_VOLET["I"]
R_BORD, R_BF, EP = 1.6, .4, 2.2                                                      # arrondi des bords, arrondi du bord de fuite, epaisseur de la peau (4 mm seulement entre la peau et le dessus du rail interieur)
PEINT = "fuselage_ext"
FE_I, FE_E, RF = 285.0, 172.0, 14.0                                                  # intrados des langues : la fente du rail se ferme a ces abscisses (le bout du rail passe 4 a 6 mm devant, sur toute la course), conges de 14 mm ; derriere, la peau est pleine jusqu'au bord de fuite. [M] presence : N2PD, XO125 et N961PG, aucun vide entre la poupe des carenages et le volet
S_TIP = 19.0                                                                         # pointe avant de la bande d'intrados de la langue interieure, entre la plaque de bout et le flanc du carenage


def bord_i(s):
    """T du bord d'intrados de la langue interieure, cote rail : cache par le haut du carenage mobile, 2,2 mm en dedans de son flanc"""
    return T0["I"] + _MV.flanc("I", 0, s) + 2.2


def unite(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def coin_i(n, retrait):
    """coin avant de la langue interieure, du plan volet_i au fond de l'encoche, en retrait de `retrait` mm : [(s, T, vs, vT)], v = vecteur unite vers le vide ; points serres la ou la courbe tourne"""
    if _TV > -40: q = np.radians(np.linspace(0, 90, 400)); P = np.stack([SI + EA - EA * np.sin(q), VI + EB - EB * np.cos(q)], 1)
    else: C = np.array(_COIN[::-1], float); C[:, 0] += SI - 76; C[:, 1] = T0["I"] + C[:, 1]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; P = G.spline(l, C)(np.linspace(0, l[-1], 400))
    d = unite(np.gradient(P, axis=0)); v = np.stack([d[:, 1], -d[:, 0]], 1); v = v if v[200] @ (-1, -1) > 0 else -v; v[0], v[-1] = (0, -1), (-1, 0); P = P - retrait * v; a = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    c = np.abs(np.gradient(a)).cumsum(); c = c / c[-1] + .5 * l / l[-1]; k = np.interp(np.linspace(c[0], c[-1], n), c, np.arange(400)); f = lambda A: np.stack([np.interp(k, np.arange(400), A[:, i]) for i in (0, 1)], 1); return [(*p, *w) for p, w in zip(f(P).tolist(), unite(f(v)).tolist())]


# ================================================================== surface du volet, en table
class Surface:
    """contour (s, h) du volet dans des plans T = constante, suivi par un parametre w commun a tous les plans (0 = bord de fuite haut, W = bord de fuite bas) ; l = longueur depuis le bord de fuite haut (mm).
    Section_volet descend de 4,7 mm sur 6,6 mm juste derriere la levre : la photo DGA (volet sorti) ne montre AUCUNE marche a cet endroit (luminosite constante a 2 niveaux pres) ; la descente est donc etalee en S sur RACC de la corde visible. L'angle du bas du nez est arrondi."""
    NA, NR, NC, NZ, NB = 12, 14, 96, 6, 15
    RACC = .30

    def __init__(self):
        xs = np.r_[np.arange(28.6, 40, 1.0), np.arange(40, 64, 3.0), np.arange(64, 197, 6.0), np.arange(197, 204.2, 1.0)]; nez = np.array([G.section_volet(x, 161, 2)[2:163] for x in xs]); I, E = T0["I"], T0["E"]
        self.t = np.r_[np.arange(min(I - 46, VI - 14), I + 128, 6.0), np.linspace(I + 136, E - 66, 73), np.arange(E - 62, E + 38, 6.0)]; Q = []
        for t in self.t:
            cle = (G.RAIL_I, t - I); x = np.full(161, float(G.axe_volet(32.3)[0]) + t / IN)
            for _ in range(7):
                k = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); f = ((x - xs[k]) / (xs[k + 1] - xs[k]))[:, None]; j = np.arange(161); q = nez[k, j] * (1 - f) + nez[k + 1, j] * f; x = G.x_plan(cle, q[:, 1], q[:, 0])
            N = G.sht(np.stack([x, q[:, 1], q[:, 0]], 1))[:, :2]; K = self._peau(cle, "h"); B = self._peau(cle, "b"); Q.append(self._assemble(K, N, B))
        self.q = np.array(Q); self._couvre_chariot(); self.W = self.q.shape[1] - 1; self.l = np.concatenate([np.zeros((len(self.t), 1)), np.cumsum(np.linalg.norm(np.diff(self.q, axis=1), axis=2), 1)], 1)
        dw = np.array([np.gradient(q, l, axis=0, edge_order=2) for q, l in zip(self.q, self.l)]); dt = np.gradient(self.q, self.t, axis=0, edge_order=2); z = np.zeros(dw.shape[:2] + (1,)); a = unite(np.concatenate([dw, z], 2)); b = np.concatenate([dt, z + 1], 2); self.e = a; self.n = unite(np.cross(a, b))
        self.av = self.q[:, :, 0].argmin(1)                                          # indice du point le plus avance

    def _couvre_chariot(self, jeu=5.0):
        """[E] nez plus plein pres du rail interieur : sur la photo DGA la peau recouvre le chariot jusqu'au bord de la fente, alors que son ame (contour releve sur la photo de la piece par mecavolet) depasserait
        le nez commun de 14 mm vers s = -75. La peau est ecartee juste assez pour passer 5 mm au-dessus (2,2 de peau, 2,8 de jeu) dans la baie du rail (t < 38) ;
        a partir de t = 74, ou commence le panneau du logement de l'aile, elle reste 2 mm sous lui, puis rejoint le nez commun a t = 400 (l'horizon du nez de la photo est 8 a 11 mm au-dessus du nez commun jusqu'a t = 130, 6 mm au-dela)."""
        I = T0["I"]; q = self._ligne_brute(I + 28.0); k = int(q[:, 0].argmin()); n = self._n2(q); C = np.array(CONTOUR_I); u = np.arange(0, 30.01, .25); P = q[:, None] + u[None, :, None] * n[:, None]; f = P.reshape(-1, 2); d = np.where(T.dedans(f, C), -1.0, 1.0) * T.distance(f, C); d = d.reshape(P.shape[:2])
        besoin = np.array([u[np.nonzero(r < jeu)[0][-1]] + .25 if (r < jeu).any() else 0.0 for r in d]); besoin[k:] = 0; besoin[q[:, 1] < 400] = 0; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        A = (besoin[None] - (l[:, None] - l[None]) ** 2 / 180.0).max(1).clip(0); g = np.exp(-.5 * ((l[:, None] - l[None]) / 11.0) ** 2) * np.gradient(l); A = (g @ A) / g.sum(1); m = besoin > .5
        if not m.any(): self.bosse = (0.0,) * 4; return
        A *= max(1.0, float((besoin[m] / np.maximum(A[m], .3)).max())); z = np.clip((l[k] - l) / 25.0, 0, 1); A *= z * z * (3 - 2 * z); z = np.clip((66.0 - q[:, 0]) / 40.0, 0, 1); A *= z * z * (3 - 2 * z)
        for _ in range(2):                                                           # pas de creux : enveloppe convexe du dessus, puis lissage leger
            c = q + A[:, None] * n; j = [0]
            for i in range(1, k + 1):
                while len(j) > 1 and np.cross(c[j[-1]] - c[j[-2]], c[i] - c[j[-1]]) < 0: j.pop()
                j.append(i)
            e = c[j]; h = np.array([np.interp(x, np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))][j], np.arange(len(j))) for x in np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]]); i0 = np.clip(np.floor(h).astype(int), 0, len(j) - 2); p = e[i0] + (h - i0)[:, None] * (e[i0 + 1] - e[i0]); z = q[:, 0] < 40; z[k:] = False; A = np.where(z, np.maximum(A, ((p - q) * n).sum(1)), A); g = np.exp(-.5 * ((l[:, None] - l[None]) / 5.0) ** 2) * np.gradient(l); A = np.where(np.arange(len(A)) < k, (g @ A) / g.sum(1), 0.0)
        self.bosse = (float(A.max()), float(q[A.argmax(), 0]))
        L = G.logement_volet(float(G.axe_volet(32.3)[0]) + 90 / IN, 97); L = G.sht(np.stack([np.full(97, float(G.axe_volet(32.3)[0]) + 90 / IN), L[:, 1], L[:, 0]], 1))[:, :2]; qb = self._ligne_brute(I + 90.0); nb = self._n2(qb); B = np.zeros(len(A))
        for i in range(k):                                                           # place entre le nez commun et le panneau du logement, le long de la normale
            if A[i] < .05: continue
            a, d = L[:-1] - qb[i], np.diff(L, axis=0); det = nb[i, 0] * -d[:, 1] + nb[i, 1] * d[:, 0]; u_ = (a[:, 0] * -d[:, 1] + a[:, 1] * d[:, 0]) / np.where(np.abs(det) < 1e-9, 1e-9, det); v_ = (nb[i, 0] * a[:, 1] - nb[i, 1] * a[:, 0]) / np.where(np.abs(det) < 1e-9, 1e-9, det); z = u_[(v_ >= 0) & (v_ <= 1) & (u_ > 0)]; B[i] = min(A[i], max(0.0, (z.min() if len(z) else 10.0) - 2.6))
        g = np.exp(-.5 * ((l[:, None] - l[None]) / 7.0) ** 2) * np.gradient(l); B = np.minimum((g @ B) / g.sum(1), A); S = lambda x: (lambda v: v * v * (3 - 2 * v))(float(np.clip(x, 0, 1)))
        for i, t in enumerate(self.t):
            d = B * S((I + 400.0 - t) / 326.0) + (A - B) * S((I + 74.0 - t) / 36.0)
            if d.max() > 1e-6: self.q[i] = self.q[i] + d[:, None] * self._n2(self.q[i])
        self.bosse += (float(B.max()), float(q[B.argmax(), 0]))

    def _ligne_brute(self, t): i = int(np.searchsorted(self.t, t) - 1); f = (t - self.t[i]) / (self.t[i + 1] - self.t[i]); return self.q[i] * (1 - f) + self.q[i + 1] * f

    @staticmethod
    def _n2(q): d = np.gradient(q, axis=0); return unite(np.stack([d[:, 1], -d[:, 0]], 1))

    @staticmethod
    def _peau(cle, face, n=27):
        f = np.linspace(0, 1, n); x = np.full(n, 33.0 if cle[1] < 2000 else 199.0)
        for _ in range(9):
            a0 = G.a_bf(x); a1 = (G.LEVRE(x) - .26) if face == "h" else G.VOLET_AV(x); a = a0 + f * (a1 - a0) if face == "h" else a1 + f * (a0 - a1); y = (G.y_haut if face == "h" else G.y_bas)(x, a); x = G.x_plan(cle, y, a)
        return G.sht(np.stack([x, y, a], 1))[:, :2]

    def _assemble(self, K, N, B):
        L = lambda q: np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; lk, ln, lb = L(K), L(N), L(B); fk, fn, fb = G.spline(lk, K), G.spline(ln, N), G.spline(lb, B); d = .05; z0 = lk[-1] * (1 - self.RACC)
        p0, p1 = fk(np.array([z0]))[0], fn(np.array([1.0]))[0]; t0, t1 = unite(p0 - fk(np.array([z0 - d]))[0]), unite(fn(np.array([1.0 + d]))[0] - p1); u = np.linspace(0, 1, self.NR + 2)[1:-1, None]; k = float(np.linalg.norm(p1 - p0))
        S = (2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * k * t0 + (-2 * u ** 3 + 3 * u ** 2) * p1 + (u ** 3 - u ** 2) * k * t1
        c0, v, c1 = fn(np.array([ln[-1] - 6.0]))[0], B[0], fb(np.array([5.0]))[0]; u = np.linspace(0, 1, self.NZ + 2)[1:-1, None]; Z = (1 - u) ** 2 * c0 + 2 * u * (1 - u) * v + u ** 2 * c1
        return np.concatenate([fk(np.linspace(0, z0, self.NA)), S, fn(np.linspace(1.0, ln[-1] - 6.0, self.NC)), Z, fb(np.linspace(5.0, lb[-1], self.NB))])

    def _i(self, t): k = np.clip(np.searchsorted(self.t, t) - 1, 0, len(self.t) - 2); return k, (t - self.t[k]) / (self.t[k + 1] - self.t[k])

    def _lit(self, A, w, t):
        w, t = np.broadcast_arrays(np.asarray(w, float), np.asarray(t, float)); i, f = self._i(t); j = np.clip(np.floor(w).astype(int), 0, self.W - 1); g = w - j; e = (Ellipsis,) + (None,) * (A.ndim - 2); f, g = f[e], g[e]
        return (A[i, j] * (1 - g) + A[i, j + 1] * g) * (1 - f) + (A[i + 1, j] * (1 - g) + A[i + 1, j + 1] * g) * f

    def ligne(self, A, t): i, f = self._i(float(t)); return A[i] * (1 - f) + A[i + 1] * f
    def pt(self, w, t): q = self._lit(self.q, w, t); return np.concatenate([q, np.broadcast_to(np.asarray(t, float), q.shape[:-1])[..., None]], -1)
    def no(self, w, t): return unite(self._lit(self.n, w, t))
    def el(self, w, t): return unite(self._lit(self.e, w, t))
    def lg(self, w, t): return self._lit(self.l, w, t)
    def total(self, t): return float(self.ligne(self.l, t)[-1])
    def w_l(self, l, t): return float(np.interp(l, self.ligne(self.l, t), np.arange(self.W + 1)))      # longueur -> w
    def w_s(self, s, t): q = self.ligne(self.q, t)[:, 0]; k = int(q.argmin()); return float(np.interp(-s, -q[:k + 1], np.arange(k + 1)))      # abscisse s sur le DESSUS -> w
    def w_sb(self, s, t): q = self.ligne(self.q, t)[:, 0]; k = int(q.argmin()); return float(np.interp(s, q[k:], np.arange(k, self.W + 1)))      # et sur le DESSOUS
    def w_h(self, h, t): q = self.ligne(self.q, t); k = int(q[:, 0].argmin()); m = int(q[:k + 1, 1].argmax()); return float(np.interp(-h, -q[m:k + 1, 1], np.arange(m, k + 1)))      # hauteur h sur le DEVANT du nez -> w
    def haut(self, s, t): return float(self.pt(self.w_s(s, t), t)[1])
    def bas(self, s, t): return float(self.pt(self.w_sb(s, t), t)[1])
    def s_bf(self, t): return float(self.ligne(self.q, t)[0, 0])


try:
    import mouv_aile_mecavolet as _MV                                                # boulons des chariots, definis par le module du mecanisme
    BOULONS = {k: [tuple(float(c) for c in q[:2]) for q in d["boulons"]] for k, d in (("I", _MV.CHARIOT_I), ("E", _MV.CHARIOT_E))}; CONTOUR_I = [tuple(float(c) for c in q[:2]) for q in _MV.CHARIOT_I["contour"]]
except Exception:
    BOULONS = dict(I=[(-111.9, 397.7), (-8.2, 389.2), (-9.9, 448.5), (69.5, 395.9), (73.3, 453.4)], E=[(-52.6, 249.9), (16.0, 223.9), (42.6, 245.0)]); CONTOUR_I = [(-121.4, 398.4), (-72.5, 336.1), (-34.0, 337.4), (8.2, 377.3), (77.6, 393.6), (70.3, 427.0), (82.2, 454.4), (73.1, 462.7), (-7.6, 459.0), (-80.9, 453.4), (-85.0, 451.1)]
SU = Surface()


def _dp(Q, tol):
    """points a garder d'une ligne brisee (Douglas-Peucker), indices"""
    G_ = {0, len(Q) - 1}; pile = [(0, len(Q) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        p, q = Q[a], Q[b]; d = q - p; x = Q[a + 1:b]; t = np.clip(((x - p) * d).sum(1) / max((d * d).sum(), 1e-12), 0, 1); e = np.linalg.norm(x - p - t[:, None] * d, axis=1); k = int(e.argmax())
        if e[k] > tol: k += a + 1; G_.add(k); pile += [(a, k), (k, b)]
    return sorted(G_)


# ================================================================== maillage du corps
class Tas:
    """sommets, faces, normales et UV par coin, finitions : assemblage direct d'un objet a normales exactes"""
    def __init__(self): self.v, self.f, self.n, self.u, self.m = [], [], [], [], []; self.k = 0
    def som(self, Q): Q = np.asarray(Q, float).reshape(-1, 3); i = np.arange(self.k, self.k + len(Q)); self.v.append(Q); self.k += len(Q); return i
    def face(self, f, n, u, m): self.f.append(tuple(int(i) for i in f)); self.n += [tuple(x) for x in n]; self.u += [tuple(x) for x in u]; self.m.append(m)
    def objet(self, nom): return T._objet(nom, vers_h(np.concatenate(self.v)), self.f, dir_h(np.array(self.n)), np.array(self.u), self.m)


def _cdt(P, boucles, aretes=(), interieur=None):
    """triangulation contrainte dans le plan des indices ; boucles : listes d'indices (contour direct, puis trous) ; rend les triangles (indices de P)"""
    E = [(b[i], b[(i + 1) % len(b)]) for b in boucles for i in range(len(b))] + list(aretes); r = delaunay_2d_cdt([Vector((float(x), float(y))) for x, y in P], E, [], 0, 1e-9, True); V = np.array([tuple(v) for v in r[0]]); ori = r[3]; retour = np.array([o[0] if o else -1 for o in ori])
    assert (retour >= 0).all(), "points ajoutes par la triangulation"
    t = T._sans_eclats(V, np.array([f for f in r[2]], int), 1.0, T.dedans, [np.asarray(P)[b] for b in boucles]); return retour[t]


def corps():
    r, rt = R_BORD, R_BF; a, b, c = SU.ligne(SU.q, NI + 8), SU.ligne(SU.q, (NI + NE) / 2), SU.ligne(SU.q, NE - 8); rows = _dp(np.concatenate([a, b * 1.1, c * 1.2], 1), .20)
    x = [rows[0]]                                                                    # rangees : au plus 95 mm d'ecart
    for k in rows[1:]:
        n = max(1, math.ceil(float(SU.lg(k, NI) - SU.lg(x[-1], NI)) / 95)); x += list(np.linspace(x[-1], k, n + 1)[1:])
    rows = np.array(x, float); C1, C2 = NI + 1370.0, NI + 2800.0                     # coupures d'UV
    milieu = [NI + 44, NI + 85, NI + 170, NI + 340, NI + 620, NI + 980, C1, NI + 1840, NI + 2320, C2, NI + 3180, NI + 3560, NE - 380, NE - 180, NE - 75, NE - 22]
    langue = list(np.linspace(VI + r, FENTE + r, max(2, round((FENTE - VI) / 16.0)) + 1)); cols = np.array(langue + [NI + r] + milieu + [NE - r, VE - 40, VE - 26, VE - 12, VE - r]); iw = lambda w: np.interp(w, rows, np.arange(len(rows))); it = lambda t: np.interp(t, cols, np.arange(len(cols)))
    B = []; pose = lambda w, t, ol, ot, g="", rr=r: B.append((float(w), float(t), ol, ot, rr, g))      # contour direct (w, T) : point du bord de la face, vecteur vers le vide (l, T), rayon, genre
    entre = lambda w0, w1: [w for w in rows if min(w0, w1) + .35 < w < max(w0, w1) - .35][::1 if w1 > w0 else -1]; creux = lambda t, m, d: 1.5 * (1 - min(1.0, abs(t - m) / d) ** 2)
    # --- bout interieur : bord de fuite, plan volet_i, coin avant en ellipse (photo DGA), fond de l'echancrure, conge
    pose(SU.w_l(rt, VI + r), VI + r, -rt, -r, "bf", 1.0); w0, w1 = SU.w_l(rt, VI + r), SU.w_s(SI + EA, VI + r)
    for w in entre(w0, w1): pose(w, VI + r, 0, -r)
    for s, t, vs, vt in coin_i(8 if EA < 60 else 16, r): pose(SU.w_s(s, t), t, -r * vs, r * vt)
    Rc = 4 + r; tc = FENTE + r - Rc                                                     # fond de l'encoche, conge serre
    for t in np.linspace(VI + EB, tc, 4)[1:-1]: pose(SU.w_s(SI + r, t), t, r, 0)
    for q in np.linspace(0, 90, 5): q = math.radians(q); s, t = SI + r - Rc + Rc * math.cos(q), tc + Rc * math.sin(q); pose(SU.w_s(s, t), t, r * math.cos(q), -r * math.sin(q))
    wr = SU.w_h(H_RETOUR, FENTE + r); dl = lambda e, t: SU.w_l(float(SU.lg(wr, t)) + e, t); w0, w1 = SU.w_s(SI + r - Rc, FENTE + r), dl(-r - Rc, FENTE + r)
    for w in entre(w0, w1): pose(w, FENTE + r, 0, -r)                                   # bord de la fente, le long du rail, jusqu'au devant du nez
    for q in np.linspace(0, 90, 5): q = math.radians(q); t = FENTE + r + Rc - Rc * math.cos(q); pose(dl(-r - Rc + Rc * math.sin(q), t), t, r * math.sin(q), -r * math.cos(q))
    for q in np.linspace(0, 90, 5): q = math.radians(q); t = NI + r - Rc + Rc * math.sin(q); pose(dl(-r + Rc - Rc * math.cos(q), t), t, r * math.cos(q), -r * math.sin(q))
    w0, w1 = dl(-r + Rc, NI + r), SU.w_sb(FE_I - RF, NI + r); Rc = 8 + r; dos = lambda s, t, vs, vt: pose(SU.w_sb(s, t), t, r * vs, r * vt); ligne = lambda t: SU.w_l(SU.total(t) - rt, t)
    for w in entre(w0, w1): pose(w, NI + r, 0, -r)
    # --- intrados de la langue interieure : fond de la fente du rail, bord cache par le carenage, pointe avant, pied de la plaque de bout
    tb = bord_i(FE_I - RF)
    for q in np.radians(np.linspace(0, 90, 6)): dos(FE_I - RF + (RF + r) * math.sin(q), NI - RF + (RF + r) * math.cos(q), -math.sin(q), -math.cos(q))
    for t in np.linspace(NI - RF, tb + RF, 4)[1:-1]: dos(FE_I + r, t, -1, 0)
    for q in np.radians(np.linspace(90, 0, 6)): dos(FE_I - RF + (RF + r) * math.sin(q), tb + RF - (RF + r) * math.cos(q), -math.sin(q), math.cos(q))
    W = np.array(_trace_i(r))[::-1]; paroi = lambda s: float(np.interp(s, W[:, 0], W[:, 1])); q = FE_I - RF - 12; w0, w1 = SU.w_sb(q, bord_i(q) - r), SU.w_sb(S_TIP + r, bord_i(S_TIP + r) - r)
    for s in sorted({round(float(SU.pt(w, bord_i(100.0))[0]), 1) for w in entre(w0, w1)} | {220.0, 160.0}, reverse=True): d = unite([10.0, bord_i(s + 5) - bord_i(s - 5)]); dos(s, bord_i(s) - r, -d[1], d[0])
    q = S_TIP + r; pose(SU.w_sb(q, bord_i(q) - r), bord_i(q) - r, -r, r); pose(SU.w_sb(q, paroi(q)), paroi(q), -r, -r); fin_ = SI + EA - 6; pts = sorted({round(float(s), 1) for s in W[:, 0] if q + 12 < s < fin_} | {round(float(SU.pt(w, paroi(60.0))[0]), 1) for w in entre(SU.w_sb(q + 10, paroi(q)), SU.w_sb(118.0, paroi(100.0)))})
    for s in pts: d = unite([4.0, paroi(s + 2) - paroi(s - 2)]); dos(s, paroi(s), d[1], -d[0])
    for w in entre(SU.w_sb(fin_ + 4, VI + r), ligne(VI + r)): pose(w, VI + r, 0, -r)
    pose(ligne(VI + r), VI + r, rt, -r, "bas", 1.0)
    for t in langue[1:] + [NI] + milieu + [NE, VE - 40, VE - 26, VE - 12]: pose(ligne(t), t, rt, 0, "bas", rt)
    pose(ligne(VE - r), VE - r, rt, r, "bas", 1.0)
    # --- intrados de la langue exterieure : du bord de fuite au fond de la fente du rail
    for w in entre(ligne(VE - r), SU.w_sb(FE_E + r + 4, VE - r)): pose(w, VE - r, 0, r)
    for q in np.radians(np.linspace(90, 0, 4)): dos(FE_E + r + 4 - 4 * math.cos(q), VE - r - 4 + 4 * math.sin(q), -math.cos(q), math.sin(q))
    for t in np.linspace(VE - r - 4, NE + RF, 4)[1:-1]: dos(FE_E + r, t, -1, 0)
    for q in np.radians(np.linspace(90, 0, 6)): dos(FE_E - RF + (RF + r) * math.sin(q), NE + RF - (RF + r) * math.cos(q), -math.sin(q), math.cos(q))
    # --- bout exterieur
    w0, w1 = SU.w_sb(FE_E - RF, NE - r), SU.w_s(SE + r - Rc, NE - r)
    for w in entre(w0, w1): pose(w, NE - r, 0, r)
    tc = NE - r + Rc; Rv = 4.0; m = (NE + VE) / 2
    for q in np.linspace(90, 0, 6): q = math.radians(q); s, t = SE + r - Rc + Rc * math.cos(q), tc - Rc * math.sin(q); pose(SU.w_s(s, t), t, r * math.cos(q), r * math.sin(q))
    for t in np.linspace(tc, VE - r - Rv, 5)[1:-1]: pose(SU.w_s(SE + r + creux(t, m, 18), t), t, r, 0)
    for q in np.linspace(0, 90, 5): q = math.radians(q); s, t = SE + r + Rv - Rv * math.cos(q), VE - r - Rv + Rv * math.sin(q); pose(SU.w_s(s, t), t, r * math.cos(q), r * math.sin(q))
    w0, w1 = SU.w_s(SE + r + Rv, VE - r), SU.w_l(rt, VE - r)
    for w in entre(w0, w1): pose(w, VE - r, 0, r)
    pose(w1, VE - r, -rt, r, "bf", 1.0); haut = [t for t in cols[1:-1] if abs(t - NI - r) > .1 and abs(t - NE + r) > .1] + [NI, NE]
    for t in sorted(haut)[::-1]: pose(SU.w_l(rt, t), t, -rt, 0, "bf", rt)
    # --- sommets : face, puis trois anneaux de bord
    X = Tas(); w, t, ol, ot, rr = [np.array([b_[i] for b_ in B], float) for i in range(5)]; g = [b_[5] for b_ in B]; nb = len(B); P, N, e = SU.pt(w, t), SU.no(w, t), SU.el(w, t); et = np.cross(N, e); M = ol[:, None] * e + ot[:, None] * et; s2 = math.sqrt(.5); b0 = X.som(P); b1 = X.som(P + s2 * M - (1 - s2) * rr[:, None] * N); b2 = X.som(P + M - rr[:, None] * N); soude = {}; b3 = []
    for k in range(nb):
        if g[k]:                                                                     # bord de fuite : les deux peaux se rejoignent au milieu de l'epaisseur
            tk = t[k] + ot[k]; cle = round(tk, 2)
            if cle not in soude: q = SU.ligne(SU.q, tk); soude[cle] = X.som([[*(q[0] + q[-1]) / 2, tk]])[0]
            b3.append(soude[cle])
        else: b3.append(X.som([P[k] + M[k] - EP * N[k]])[0])
    b3 = np.array(b3); ML, N1 = unite(M), None; N1 = unite(ML + N); la = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))] / IN; suiv = (np.arange(nb) + 1) % nb
    prof = np.linalg.norm(np.concatenate(X.v)[b3] - np.concatenate(X.v)[b2], axis=1)
    for A, NA, hA, D, ND, hD in ((b0, N, 0 * rr, b1, N1, .78 * rr), (b1, N1, .78 * rr, b2, ML, 1.57 * rr), (b2, ML, 1.57 * rr, b3, ML, 1.57 * rr + prof)):
        for i in range(nb):
            j = suiv[i]; o = 6000 + 500.0 * math.floor(la[i] / 60.0); f = (A[i], D[i], D[j], A[j])
            if len(set(f)) == 4: X.face(f, (NA[i], ND[i], ND[j], NA[j]), [(o + la[i], -hA[i] / IN), (o + la[i], -hD[i] / IN), (o + la[i + 1], -hD[j] / IN), (o + la[i + 1], -hA[j] / IN)], PEINT)
    # --- trous de drainage : deux coupelles sombres de 8 mm dans la peau d'intrados
    trous = []; aide = []
    for x_, a_ in DRAINS:
        q = G.sht(G.P3(x_, G.y_bas(x_, a_), a_)); wc = SU.w_sb(q[0], q[2]); lc = float(SU.lg(wc, q[2])); m = 14; th = -np.arange(m) * 2 * math.pi / m; tt = q[2] + 4.5 * np.sin(th); ww = np.array([SU.w_l(lc + 4.5 * math.cos(z), t_) for z, t_ in zip(th, tt)]); Pt, Nt, Et = SU.pt(ww, tt), SU.no(ww, tt), SU.el(ww, tt); Mt = -np.cos(th)[:, None] * Et - np.sin(th)[:, None] * np.cross(Nt, Et)
        an = [X.som(Pt), X.som(Pt + .5 * Mt - .5 * Nt), X.som(Pt + .5 * Mt - EP * Nt), X.som(Pt + .5 * Mt - 7 * Nt)]; trous.append((ww, tt, an[0])); no = [Nt, Mt, Mt, Mt]; hh = [0, .8, 2.5, 7.3]
        for z in range(3):
            for i in range(m): j = (i + 1) % m; l0, l1 = i * 28 / m / IN + 9000, (i + 1) * 28 / m / IN + 9000; X.face((an[z][i], an[z + 1][i], an[z + 1][j], an[z][j]), (no[z][i], no[z + 1][i], no[z + 1][j], no[z][j]), [(l0, -hh[z] / IN), (l0, -hh[z + 1] / IN), (l1, -hh[z + 1] / IN), (l1, -hh[z] / IN)], PEINT if z < 2 else "interieur_noir")
        for i in range(1, m - 1): f = (0, i + 1, i); X.face([an[3][k] for k in f], [Nt[k] for k in f], [(9002 + 4 * math.cos(th[k]) / IN, 4 * math.sin(th[k]) / IN) for k in f], "interieur_noir")
        for z in np.arange(8) * math.pi / 4: aide.append((SU.w_l(lc + 20 * math.cos(z), q[2] + 20 * math.sin(z)), q[2] + 20 * math.sin(z)))
    # --- face exterieure : grille d'indices, contour impose, deux lignes de coupe d'UV
    fines = [NI + 10, NI + 18, NI + 26, NI + 34]; z0, z1 = SU.w_s(66, NI + 20), SU.w_h(H_RETOUR - 14, NI + 20)      # colonnes serrees sur le raccord du nez releve
    ib = np.stack([iw(w), it(t)], 1); gw, gt = np.meshgrid(rows, cols); hw, ht = np.meshgrid([z for z in rows if z0 < z < z1], fines); gr = np.concatenate([np.stack([gw.ravel(), gt.ravel()], 1), np.stack([hw.ravel(), ht.ravel()], 1)]); ig = np.stack([iw(gr[:, 0]), it(gr[:, 1])], 1); ok = T.dedans(ig, ib); ok[ok] = T.distance(ig[ok], ib) > .28
    for q in aide: ok &= ~((np.abs(ig[:, 0] - iw(q[0])) < .16) & (np.abs(ig[:, 1] - it(q[1])) < .1))
    gr = np.concatenate([gr[ok], aide]); ii = X.som(SU.pt(gr[:, 0], gr[:, 1])); par = [np.stack([w, t], 1)] + [np.stack([h[0], h[1]], 1) for h in trous] + [gr]; glob = np.concatenate([b0] + [h[2] for h in trous] + [ii]); par = np.concatenate(par); ind = np.stack([iw(par[:, 0]), it(par[:, 1])], 1); bou = [list(range(nb))]; o = nb
    for h in trous: bou.append(list(range(o, o + len(h[0])))); o += len(h[0])
    ar = []
    for c_ in (C1, C2): z = np.nonzero(np.abs(par[:, 1] - c_) < 1e-6)[0]; z = z[np.argsort(par[z, 0])]; ar += list(zip(z[:-1].tolist(), z[1:].tolist()))
    tri = _cdt(ind, bou, ar); PN, lu = SU.no(par[:, 0], par[:, 1]), SU.lg(par[:, 0], par[:, 1]) / IN
    for f in tri: z = par[f, 1].mean(); o = 300.0 * ((z > C1) + (z > C2)); X.face(glob[f], PN[f], [(o + lu[k], par[k, 1] / IN) for k in f], PEINT)
    # --- revers des bouts (dessous des langues, ourlets de 2 mm) et faces planes des nervures
    for cote, tn, k0, k1 in (("I", RI, next(k for k in range(nb) if g[k] == "bf" and t[k] == NI), next(k for k in range(nb) if g[k] == "bas" and t[k] == NI)), ("E", RE, next(k for k in range(nb) if g[k] == "bas" and t[k] == NE), next(k for k in range(nb) if g[k] == "bf" and t[k] == NE))):
        ka = list(range(k0, nb)) + list(range(k1 + 1)) if cote == "I" else list(range(k0, k1 + 1)); lt = SU.total(tn); wb = [SU.w_l(3.0, tn)] + [z for z in rows if SU.w_l(3.0, tn) + .5 < z < SU.w_l(lt - 3.0, tn) - .5] + [SU.w_l(lt - 3.0, tn)]; wb = np.array(wb[::-1] if cote == "I" else wb); tb = np.full(len(wb), tn); Qb = SU.pt(wb, tb) - EP * SU.no(wb, tb); Qb[:, 2] = tn; Qb[0] = Qb[-1] = (Qb[0] + Qb[-1]) / 2; nn = X.som(Qb[:-1]); nn = np.r_[nn, nn[0]]
        co = langue + [NI + r, RI] if cote == "I" else [RE, NE - r, VE - 40, VE - 26, VE - 12, VE - r]; jt = lambda z: np.interp(z, co, np.arange(len(co))); pa = np.concatenate([np.stack([w[ka], t[ka]], 1), np.stack([wb, tb], 1)]); ia = np.stack([iw(pa[:, 0]), jt(pa[:, 1])], 1); gw, gt = np.meshgrid(rows, co[1:-2] if cote == "I" else co[2:5]); gr = np.stack([gw.ravel(), gt.ravel()], 1); ig = np.stack([iw(gr[:, 0]), jt(gr[:, 1])], 1); ok = T.dedans(ig, ia); ok[ok] = T.distance(ig[ok], ia) > .3; gr = gr[ok]
        ji = X.som(SU.pt(gr[:, 0], gr[:, 1]) - EP * SU.no(gr[:, 0], gr[:, 1])); pa = np.concatenate([pa, gr]); dbl = {}      # au bord de fuite, les deux revers se rejoignent sur des sommets a eux (sinon quatre faces sur la meme arete)
        for k in ka:
            tk = t[k] + ot[k]
            if g[k] and min(abs(tk - VI), abs(tk - VE)) > .05 and round(tk, 2) not in dbl: dbl[round(tk, 2)] = X.som(np.concatenate(X.v)[b3[k]])[0]
        gl = np.r_[[dbl.get(round(t[k] + ot[k], 2), b3[k]) if g[k] else b3[k] for k in ka], nn, ji]; tri = _cdt(np.stack([iw(pa[:, 0]), jt(pa[:, 1])], 1), [list(range(len(ia)))]); PN, lu = -SU.no(pa[:, 0], pa[:, 1]), SU.lg(pa[:, 0], pa[:, 1]) / IN; o = 3000 + 100 * (cote == "E")
        for f in tri[:, ::-1]:
            if len(set(gl[f])) == 3: X.face(gl[f], PN[f], [(o - lu[k], pa[k, 1] / IN) for k in f], PEINT)
        n0 = (0, 0, -1.0 if cote == "I" else 1.0); po = Qb[:-1, :2]
        for f in tessellate_polygon([[Vector((x_, y_, 0)) for x_, y_ in po]]):
            u, v, z = (po[k] for k in f); s_ = (v[0] - u[0]) * (z[1] - u[1]) - (v[1] - u[1]) * (z[0] - u[0])
            if abs(s_) < 1e-9: print("nervure : triangle plat", f)
            f = f if (s_ > 0) == (cote == "E") else f[::-1]; X.face([nn[k] for k in f], [n0] * 3, [(o + 60 + n0[2] * po[k][0] / IN, po[k][1] / IN) for k in f], PEINT)
    return X.objet("VOLET_CORPS")


# ================================================================== petits solides poses dans (s, h, T)
def solide(A, fin, fins=None):
    """solide mene : A (n, m, 3), n anneaux fermes de m points, en mm (s, h, T) ; bouts pleins. fins : une finition par cote de l'anneau"""
    A = np.asarray(A, float); n, m = A.shape[:2]; F, UV, M = [], [], []; lo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))] / IN; tr = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.roll(A, -1, 1) - A, axis=2), 1)], 1) / IN
    for i in range(n - 1):
        o = 200.0 * math.floor(lo[i] / 60.0)
        for j in range(m): k = (j + 1) % m; F.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j)); UV.append([(o + lo[i], tr[i, j]), (o + lo[i], tr[i, j + 1]), (o + lo[i + 1], tr[i + 1, j + 1]), (o + lo[i + 1], tr[i + 1, j])]); M.append(fins[j] if fins else fin)
    for i in (0, n - 1):
        q = A[i] - A[i].mean(0); v = np.linalg.svd(q, full_matrices=False)[2]; p = q @ v[:2].T / IN
        for f in tessellate_polygon([[Vector((x, y, 0)) for x, y in p]]):
            a, b, c = (p[k] for k in f)
            if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) < 1e-10: continue
            F.append(tuple(i * m + k for k in f)); UV.append([(1000 + 20 * (i > 0) + p[k][0], p[k][1]) for k in f]); M.append(fin)
    return Piece().ajoute(vers_h(A.reshape(-1, 3)), F, UV, M)


def mur(C, ep, bas, haut, fin=PEINT, ch=.5):
    """paroi dressee sur un chemin (s, T) ouvert, epaisseur ep ; bas(s, T) et haut(s, T) : hauteurs ; aretes du bas chanfreinees"""
    C = np.asarray(C, float); d = np.diff(C, axis=0); d = unite(d); n = np.stack([-d[:, 1], d[:, 0]], 1); m = np.concatenate([n[:1], unite(n[:-1] + n[1:]), n[-1:]]); k = np.r_[1, 1 / np.maximum((unite(n[:-1] + n[1:]) * n[:-1]).sum(1), .5), 1]; m = m * (k * ep / 2)[:, None]; A = []
    for p, v in zip(C, m):
        u = v * (1 - 2 * ch / ep); hb, hh = bas(*p), haut(*p); A.append([(p[0] + v[0], hb + ch, p[1] + v[1]), (p[0] + v[0], hh, p[1] + v[1]), (p[0] - v[0], hh, p[1] - v[1]), (p[0] - v[0], hb + ch, p[1] - v[1]), (p[0] - u[0], hb, p[1] - u[1]), (p[0] + u[0], hb, p[1] + u[1])])
    return solide(A, fin)


def pose_axe(s, h, t, sens=1): return np.block([[np.stack([G.R_VOLET, G.H_VOLET * sens, G.U_VOLET * sens], 1), vers_h([s, h, t])[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])      # Z local = +T (sens 1) ou -T (sens -1)


def disque(s, h, t0, t1, r, fin=PEINT, n=16, ch=.35):
    """bossage : cylindre de t0 (enfoui) a t1 (face, chanfreinee), le long de T"""
    e = abs(t1 - t0); return revolution([(z / IN, q / IN) for z, q in ((0, r), (e - ch, r), (e, r - ch), (e, 0))], n, fin).T(pose_axe(s, h, t0, 1 if t1 > t0 else -1))


DRAINS = [(90.4, -180.4), (131.7, -178.0)]                                           # [M] points sombres de 8 mm sous le volet
SOUS_H = lambda s, t: SU.haut(s, t) - 1.1                                            # haut des parois : dans l'epaisseur de la peau
SUR_B = lambda s, t: SU.bas(s, t) + 1.0                                              # bas des parois arriere des echancrures : 1 mm au-dessus de la peau d'intrados
def BAS_P(s, t):
    """bas des plaques de bout : fente noire au-dessus du carenage mobile, 2 mm a l'avant, 5 mm a l'arriere, refermee au bord de fuite. [M] presence et sens (F-WWRR, T7-LCNH), 2 a 3 mm sur N755JG ; [E] 5 mm (de 2 a une vingtaine de mm selon les avions)"""
    b = SU.bas(s, t); return b + min(2.0 + 3.0 * float(np.clip((s - 40) / (.7 * SU.s_bf(t) - 40), 0, 1)), .34 * (SU.haut(s, t) - b))


def bossages():
    p = [disque(s, h, RI + .5, RI - 1.0, 9.0) for s, h in BOULONS["I"]] + [disque(s, h, RE - .5, RE + 1.0, 8.4) for s, h in BOULONS["E"][:1]]
    # nervure exterieure : deux boulons du chariot tombent au ras et au-dessous de la peau d'intrados : une patte descend dans le carenage
    a, b = np.array(BOULONS["E"][1]), np.array(BOULONS["E"][2]); C = [(a[0] - 11, 262), (a[0] - 11, a[1])] + [(a[0] + 11 * math.cos(q), a[1] + 11 * math.sin(q)) for q in np.radians([200, 225, 250, 275, 300])] + [(b[0] + 10 * math.cos(q), b[1] + 10 * math.sin(q)) for q in np.radians([-35, -10, 15])] + [(b[0] + 9, 262)]
    return somme(p + [FO.bloc([(s / IN, h / IN) for s, h in C], 0, 3.6 / IN, .5 / IN, PEINT).T(np.block([[np.stack([G.R_VOLET, G.H_VOLET, G.U_VOLET], 1), vers_h([0, 0, RE - .4])[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]))])


def _suite(s0, s1, t, n=5):
    """abscisses d'un chemin de s0 a s1 (croissant) dans le plan T = t, serrees au droit du ressaut de la peau sous la levre"""
    q = SU.ligne(SU.q, t)[:, 0]; a, b = float(q[SU.NA + SU.NR]), float(q[SU.NA - 1]); r = [x for x in np.linspace(a, b, 6) if s0 + 3 < x < s1 - 3]; m = r[-1] if r else s0; return [s0] + r + list(np.linspace(m, s1, n + 1)[1:])


S_AVANT = 10.0                                                                       # [M] +-10 mm : les plaques de bout vont jusqu'au joint des carenages (T7-LCNH, F-WWRR, N755JG, N883CA) ; leur bord avant monte en biais jusqu'a la langue


def _biais(s_haut):
    """hauteur du haut d'une plaque : sous la peau en arriere de s_haut, en biais devant (de 4 mm au-dessus de l'intrados, a S_AVANT)"""
    def f(s, t):
        if s >= s_haut - .01: return SOUS_H(s, t)
        k = (s - S_AVANT) / (s_haut - S_AVANT); return (BAS_P(S_AVANT, t) + 4.0) * (1 - k) + SOUS_H(s_haut, t) * k
    return f


def _trace_i(dec):
    """chemin (s, t) de la plaque de bout interieure, du bord de fuite au joint des carenages : le long du bout de la langue, puis tout droit jusqu'au flanc du carenage mobile (t = -32). [M] T7-LCNH et F-WWRR : elle touche ce flanc devant et s'en ecarte vers l'arriere"""
    C = [(s, VI + dec) for s in _suite(SI + EA + 2, SU.s_bf(VI + dec) - 2, VI + dec)[::-1]] + [(s, t) for s, t, _, _ in coin_i(16, dec)[1:] if s > SI + 50]; return C + [(S_AVANT, T0["I"] - 33.5 + dec - 1.8)]


def plaque_i():
    """plaque de bout interieure : le long du bout de la langue, puis droit devant jusqu'au joint du carenage, bord avant en biais ; une paroi courbe suit en plus le coin de la langue jusqu'au passage du rail"""
    if EA > 60:
        D = _trace_i(1.8); q = D[-2]; h = q[0] - 14; n = len(D) - 1; g = lambda s: q[1] + (D[-1][1] - q[1]) * (s - q[0]) / (D[-1][0] - q[0]); k = [(s, t) for s, t, _, _ in coin_i(16, 1.8)[1:] if s <= SI + 50 and g(s) + 2.0 < t < T0["I"] - 11.5]; pied = lambda s, t: SU.bas(s, t) + (1.1 if s > S_TIP + 4 else .05)      # dans l'epaisseur de la peau d'intrados, sauf devant sa pointe
        return mur(D[:n] + [(h, g(h)), D[n]], 2.4, pied, _biais(h)) + mur([(k[0][0] + 3.0, g(k[0][0] + 3.0) + .2)] + k, 2.4, lambda s, t: SU.bas(s, t) + 1.1, SOUS_H)
    s1 = SU.s_bf(VI + 1.8) - 2; coin = [(s, t) for s, t, _, _ in coin_i(9 if EA < 60 else 16, 1.8)[1:] if t < T0["I"] - 11.5]; C = [(s, VI + 1.8) for s in _suite(SI + EA + 2, s1, VI + 1.8)[::-1]]; k = [i for i, q in enumerate(coin) if q[0] > SI + 50]; droit = C + [coin[i] for i in k]; p, q = droit[-2:]; m = (p[1] - q[1]) / (p[0] - q[0]) if EA > 60 else 0.0; h = q[0] - 14
    return mur(droit + [(s, q[1] + m * (s - q[0])) for s in (h, S_AVANT)], 2.4, BAS_P, _biais(h)) + mur([(q[0] + 2.0, q[1] + 2.0 * m)] + coin[len(k):] if EA > 60 else [(q[0] + 1.0, q[1])] + coin, 2.4, BAS_P, SOUS_H)


T_E = VE + 2.3                                                                       # face exterieure de la plaque du bout externe
def _lame(s): return 10.0 + 2.0 * min(1.0, max(0.0, s / 100.0)) - 2.0 * max(0.0, (s - 250.0) / (SU.s_bf(VE) - 250.0))      # [M] F-HAHF (vrai TBM 960, camera calee) : le trait noir du bas court a 13,5 mm sous le joint devant, 15 au milieu, 17 au bout, vu de cote ; elle descend donc de 10 a 12 mm sous l'intrados, par-dessus le flanc du carenage mobile (N755JG, TBM plus ancien : 17 a 14 ; T7-LCNH 8 a 12)


def plaque_e():
    """plaque de bout exterieure : appliquee contre la tranche de la langue, elle recouvre le haut du flanc du carenage mobile ; bord avant en biais, a partir du joint des carenages"""
    ti, tl, ch, sh = VE - .4, VE + 1.05, .5, SE - 4.0; A = []
    dessus = lambda s: (lambda b, h: h - min(1.9, .45 * (h - b)))(SU.bas(s, VE), SU.haut(s, VE)); h0, h1 = SU.bas(S_AVANT, VE) + 4.0, dessus(sh)
    for s in [S_AVANT, 38.0, sh] + [s for s in _suite(SE + 3.0, 206.0, VE, 3)] + list(np.linspace(222.0, SU.s_bf(VE) - .4, 5)): b = SU.bas(s, VE); hh = dessus(s) if s >= sh else h0 + (h1 - h0) * (s - S_AVANT) / (sh - S_AVANT); hb, hm = b - _lame(s), b + min(.9, .3 * (hh - b)); A.append([(s, h, t) for t, h in ((T_E, hb + ch), (T_E, hh - ch), (T_E - ch, hh), (ti, hh), (ti, hm), (tl, hm), (tl, hb), (T_E - ch, hb))])
    return solide(A, PEINT)


def fond_echancrures():
    """parois arriere des echancrures, fendues pour le rail (qui depasse derriere elles, volet rentre) et pour la vis du verin (au debut de la course)"""
    I, E = T0["I"], T0["E"]; s0 = SI + 11.0; hb = SUR_B(s0, RI); hv = 405.0      # cote interieur : la vis du verin (t = 9 a 26) traverse ce plan sous h = 397 jusqu'a 17 degres
    C = [(I + 28, hb), (RI + .6, hb), (RI + .6, SOUS_H(s0, RI)), (I + 11, SOUS_H(s0, I + 11)), (I + 11, hv)] + [(I + 22 + 6 * math.sin(q), hv - 6 + 6 * math.cos(q)) for q in np.radians([0, 30, 60, 90])]
    A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2], A[:3, 3] = G.U_VOLET, G.H_VOLET, G.R_VOLET, vers_h([s0 - 1.2, 0, 0]); p = FO.bloc([(t / IN, h / IN) for t, h in C], 0, 2.4 / IN, 0.0, PEINT).T(A); t0, t1 = RE - .6, VE - .2; s0 = SE + 3.0; hb = max(SUR_B(s0, t0), SUR_B(s0, t1)); C = [(t0, hb), (E - 26, hb), (E - 26, 253), (E - 12, 253), (E - 12, 280)] + [(E - 12 * math.cos(q), 280 + 11 * math.sin(q)) for q in np.radians(np.arange(15, 180, 15))] + [(E + 12, 280), (E + 12, hb), (t1, hb), (t1, SOUS_H(s0, t1)), ((t0 + t1) / 2, SOUS_H(s0, (t0 + t1) / 2)), (t0, SOUS_H(s0, t0))]
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = G.U_VOLET, G.H_VOLET, G.R_VOLET, vers_h([s0 - 1.2, 0, 0]); return p + FO.bloc([(t / IN, h / IN) for t, h in C], 0, 2.4 / IN, 0.0, PEINT).T(M)


def joints():
    """fond noir de la fente entre les plaques de bout et le carenage mobile, en retrait de .9 mm"""
    b = lambda s, t: SU.bas(s, t) - .4; h = lambda s, t: min(BAS_P(s, t) + 1.6, SU.haut(s, t) - 1.4)
    i = [(s, VI + 2.4) for s in np.r_[SU.s_bf(VI + 2.4) - 2, np.linspace(SU.s_bf(VI + 2.4) - 14, SI + EA + 4, 6)]] + ([(s, t) for s, t, _, _ in coin_i(16, 2.4)[1:] if s > SI + 60] if EA > 60 else [(S_AVANT + 2, VI + 2.4)])
    if EA > 60: i = None      # la plaque interieure descend jusqu'a la peau d'intrados de la langue : plus de fente
    f = lambda s, t: SU.bas(s, VE) - _lame(s) - 2.9; g = lambda s, t: SU.bas(s, VE) - _lame(s) + .4      # au bout externe : bande noire posee a .05 mm du flanc, sous le bord de la plaque
    return (mur(i, 1.8, b, h, "joint_noir", .3) if i else Piece()) + mur([(s, VE + .35) for s in np.linspace(S_AVANT + 1, 198.0, 6)], .6, f, g, "interieur_noir", .15)


VIS_E = [(111.0, 29.0), (192.0, 12.5)]                                               # [M] +-5 mm : s (photo DGA 110 et 193), hauteur au-dessus de la peau d'intrados (moyenne de N755JG, T7-LCNH, F-WWRR, N883CA ; 41 et 22 mm au-dessus du trait noir)
VIS_I = [(115.0, 31.0), (286.0, 25.0)]                                               # [M] +-25 mm : une vis sombre vue sur F-WWRR (l'autre y est confuse), une sur T7-LCNH (l'autre y est cachee par le ventre)
def _vis(L, t, sens): return somme([RB.tete_croix(8.8 / IN, "acier_phosphate", 1.1 / IN, 11, 0.0).T(pose_axe(s, SU.bas(s, t) + d, t, sens) @ rot("Z", 25 + 50 * i)) for i, (s, d) in enumerate(L)])
def vis_e(): return _vis(VIS_E, T_E, 1)


def vis_i():
    if EA < 60: return _vis(VIS_I, VI + .6, -1)
    C = np.array(_trace_i(.6))[::-1]; return somme([_vis([(s, d)], float(np.interp(s, C[:, 0], C[:, 1])), -1) for s, d in VIS_I])


def _uvb(S, t):
    """points (s, T) de la peau d'intrados -> coordonnees a plat de G.PEAU"""
    X = np.array([vers_h(SU.pt(SU.w_sb(s, q), q)) for s, q in zip(S, t)]); return G.uv(X[:, 0], X[:, 2], "b")


def doublure_c():
    """doublure de la plage d'appui de la chape centrale ; elle tient entre les flancs des carenages (t = -44 et 50), dont l'un ne bouge pas avec le volet"""
    c = G.RAIL_CENTRAL["chape"]; s0, s1 = c["s"][0] - 11, c["s"][1] + 11; C = T.arrondi([(s0, -35.0), (s1, -35.0), (s1, 41.0), (s0, 41.0)], 6.0, 4.0); return T.tole("VOLET_DOUBLURE_C", G.PEAU, _uvb(C[:, 0], T0["C"] + C[:, 1]), d0=-.6 / IN, d1=.8 / IN, maille=(1.6, 1.6), bord=(1.5, 1.5), biseau=.4 / IN, fin=PEINT, fin_dos=PEINT)


def ruban(t0, t1, l0, l1, ep, fin, nt, nl, ch=.6):
    """bande collee sous le nez, de T = t0 a t1 ; l0, l1 : longueurs mesurees depuis l'angle du bas du nez en remontant vers l'avant"""
    A = []; wb = SU.NA + SU.NR + SU.NC + (SU.NZ - 1) / 2; q = np.r_[l0, l0 + ch, np.linspace(l0 + ch, l1 - ch, nl)[1:-1], l1 - ch, l1]; h = np.r_[ep - ch, np.full(len(q) - 2, ep), ep - ch]
    for t in np.linspace(t0, t1, nt): L = float(SU.lg(wb, t)); w = np.array([SU.w_l(L - x, t) for x in q]); P, N = SU.pt(w, t), SU.no(w, t); A.append(np.concatenate([P + h[:, None] * N, (P - .5 * N)[::-1]]))
    return solide(A, fin)


def bande_nez(): p = [ruban(a, b, -1.0, 21.0, 1.3, "joint_caoutchouc", 8, 4) for a, b in ((RI + 6, NI + 1370.0), (NI + 1371.0, NI + 2800.0), (NI + 2801.0, RE - 6))]; return somme(p)


def meche():
    """meche d'electricite statique : la meme que celles de l'aileron (platine et sabot, gaine noire de 1,3 po, brin de 2 mm, bout dore) ; 165 mm, piquee de 25 degres, 5,3 po hors du bord de fuite. [M] +-0,1 po : N2PD, x 191,3"""
    x = 191.3; L = float(G.MECHES["l"]); bf = float(G.a_bf(x)); o, n = G.peau(x, bf + .42, "b")[0], G.norm(x, bf + .42, "b")[0]; t = G.P3(0, 0, -1.0); t = unite(t - (t @ n) * n); M = np.block([[np.stack([t, np.cross(n, t), n], 1), o[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]); g = math.radians(G.MECHES["piquee"]); d = math.cos(g) * t + math.sin(g) * n
    p = FO.bloc(FO.rect(.62, .30, .13), -.012, .035, .012, PEINT).T(M @ tra(-.02, 0, 0)) + FO.bloc(FO.rect(.34, .17, .05), .02, .15, .03, PEINT).T(M @ tra(-.06, 0, 0))
    return p + revolution([(0, 0), (0, .070), (.05, .085), (1.30, .080), (1.42, .045), (L - .55, .036), (L - .52, .052), (L - .04, .050), (L, .030), (L, 0)], 7, "meche_noire", fins=["meche_noire"] * 5 + ["jaune_vif"] * 4).T(FO.repere(o + n * .10 - t * .12, d))


# ================================================================== liste
def pieces():
    L = []; add = lambda p, nom, libelle, ref, ecl=(0, 3, -14), **o: L.append(dict(p=p, nom="VOLET_" + nom, os_="VOLET", libelle=libelle, ref=ref, eclate=ecl, atlas="Y", **o))
    co = corps(); L.append(dict(p=tole_volet(co), nom="TOLE_VOLET", os_="VOLET", libelle="Joints de l'extrados du volet, près de ses deux bouts", ref="[M] photos DGA et N2PD", eclate=(0, 3, -14), atlas="H", ouvert=1, niv=1))
    add(co, "CORPS", "Volet : peau collée sur nid d'abeilles, échancrures et nervures de bout", "[M] section_volet, bouts et échancrures d'après la photo DGA (bord de peau à 16 mm du rail intérieur) ; [E] nez relevé de 17 mm au plus au-dessus du chariot intérieur, peau de 2,2 mm")
    add(objet(bossages(), "VOLET_BOSSAGES"), "BOSSAGES", "Bossages des boulons de chariot sur les nervures de bout du volet", "[E] bossages de 1 mm, patte extérieure sous la peau ; boulons : mecavolet", (0, 3, -11))
    add(objet(plaque_i(), "VOLET_PLAQUE_I"), "PLAQUE_I", "Plaque de bout intérieure du volet, prolongée jusqu'au joint du carénage", "[M] plan volet_i, photos F-WWRR et T7-LCNH ; [E] bord avant en biais, paroi arrondie", (-4, 3, -14)); add(objet(plaque_e(), "VOLET_PLAQUE_E"), "PLAQUE_E", "Plaque de bout extérieure du volet, prolongée jusqu'au joint du carénage", "[M] plan volet_e ; bord bas 11 à 15 mm sous l'intrados et bord avant en biais : photos N755JG, T7-LCNH, F-WWRR, N883CA, +-6 mm ; [E] épaisseur 2,3 mm", (4, 3, -14))
    add(objet(fond_echancrures(), "VOLET_FONDS"), "FONDS", "Parois arrière des échancrures du volet, fendues pour le passage des rails", "[E]", (0, 1, -14)); add(objet(joints(), "VOLET_JOINTS"), "JOINTS", "Joint noir entre les plaques de bout et le carénage mobile", "[M] présence : N755JG, T7-LCNH, F-WWRR ; [E] ouverture 2 à 5,5 mm", (0, 1, -14))
    add(objet(vis_e(), "VOLET_VIS_E"), "VIS_E", "Vis sombres de la plaque de bout extérieure", "[M] photos DGA et N755JG, +-6 mm", (6, 3, -14), niv=1, ouvert=1); add(objet(vis_i(), "VOLET_VIS_I"), "VIS_I", "Vis sombres de la plaque de bout intérieure", "[M] photos F-WWRR et T7-LCNH, +-25 mm", (-6, 3, -14), niv=1, ouvert=1)
    add(doublure_c(), "DOUBLURE_C", "Doublure d'intrados sous la chape du rail central", "[E] contour, saillie .8 mm", (0, 1, -14)); add(objet(bande_nez(), "VOLET_BANDE_NEZ"), "BANDE_NEZ", "Bande de caoutchouc noir sous le nez du volet", "[M] présence, photo N755JG ; [E] largeur 22 mm", (0, 2, -11))
    add(objet(meche(), "VOLET_MECHE"), "MECHE", "Mèche d'électricité statique du volet", "[M] N2PD, D-FBNV : comme celles des ailerons", (0, 1, -18))
    return L


def tole_volet(o):
    """[M] deux joints fins de l'extrados, plaques sur la maille du corps o : pres du bout exterieur, a l'aplomb de la nervure (photo DGA) ; pres du karman, a 54 mm de lui a la levre et 72 mm au bord de fuite (N2PD vu de l'arriere, +-5 mm)"""
    t = T0["E"] - 40.5; L = [[SU.pt(SU.w_s(s, t), t) for s in np.linspace(SE + 6, SU.s_bf(t) - 1.0, 9)], [SU.pt(SU.w_s(s, t), t) for s, t in zip(np.linspace(118.0, SU.s_bf(T0["I"] + 5.0) - 1.0, 11), np.linspace(T0["I"] - 8.0, T0["I"] + 5.0, 11))]]
    return somme([RB.ruban(*RB.sur_maillage(o, vers_h(np.array(P)), dehors=(0, 1, 0)), "joint_tole", leve=.006) for P in L])






