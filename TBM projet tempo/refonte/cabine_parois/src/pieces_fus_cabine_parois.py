# -*- coding: utf-8 -*-
"""Module `cabine_parois` : garnitures hautes, plafond et ses equipements, arche de la soute (groupe FUSELAGE, planche C).
Repere H = (x vers la gauche, y vers le haut, a vers le nez), en pouces. Cotes [M] : photos calees de N960MR et de F-HAHF (T/cockpit_d/cabine/faits_cabine.md, tableaux 1.1 a 1.4), photos de Daher pour les formes.

Tout est nappe : une seule peau, du cote de la cabine, a normales exactes ; les dos, qu'on ne voit jamais, ne sont pas modelises.
  panneau(A, f, nu, C, ...)   nappe trianglee dans le plan (u, a) d'une paroi ou (x, a) d'un plafond, dont les bords se poursuivent en jupes : arrondi serre puis retour vers la structure
  rayures(A, R, ...)          nappe tendue sur une grille de points, aretes vives au-dela d'un angle
Les bords de l'embrasure des hublots tombent point pour point sur ceux de `cadre_hublot` (pieces_fus_vitrage.py) : la garniture et l'embrasure ne font qu'une surface a l'oeil."""
import math
import numpy as np
from geo import *
import formes as X
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F
import rubans as RB
import pieces_fus_cabine as CA

G_, D_ = 1, -1
DECORS, LIGNES, FEUX = [], [], []
SABLE, SOMBRE = "zp_sable", "zp_doublure"
D0 = -F.GARNI
ipl, doux, y_tab = CA.ipl, CA.doux, CA.y_tab
_un = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
_pas = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


# ================================================================== nappes a normales exactes
class Amas:
    """nappes reunies en un seul objet : points, faces, normale et UV de chaque coin, finition de chaque face"""

    def __init__(s): s.V, s.F, s.N, s.U, s.M, s.n = [], [], [], [], [], 0

    def points(s, V): V = np.asarray(V, float).reshape(-1, 3); k = s.n; s.V.append(V); s.n += len(V); return k

    def tout(s): return np.concatenate(s.V)

    def faces(s, F_, N, U, fin):
        """F_ (m, k) : numeros des points ; chaque face est tournee du cote de ses normales"""
        F_ = np.array(F_, int); N, U = np.array(N, float), np.array(U, float); q = s.tout()[F_]; g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) if F_.shape[1] == 3 else np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); r = (g * N.mean(1)).sum(1) < 0
        F_[r], N[r], U[r] = F_[r][:, ::-1], N[r][:, ::-1], U[r][:, ::-1]; s.F += [tuple(f) for f in F_.tolist()]; s.N.append(N.reshape(-1, 3)); s.U.append(U.reshape(-1, 2)); s.M += [fin] * len(F_) if isinstance(fin, str) else list(fin)

    def objet(s, nom, part=.6):
        V = s.tout(); g = np.zeros(len(V), bool); g[[i for f in s.F for i in f]] = True; r = np.cumsum(g) - 1          # sans les points qu'aucune face n'utilise
        o = T._objet(nom, V[g], [tuple(int(r[i]) for i in f) for f in s.F], np.concatenate(s.N), np.concatenate(s.U), s.M); o["ouvert"] = 1; o["part1"] = part; return o


def _coins(M, seuil=55.0):
    """section (n, 2) : angle (radians) de la normale de chaque segment a ses deux bouts, lisse avec le voisin si le pli reste sous le seuil"""
    D = np.diff(M, axis=0); t = np.unwrap(np.arctan2(D[:, 1], D[:, 0])); L = np.hypot(D[:, 0], D[:, 1]); Z = np.stack([t, t], 1)
    for i in range(1, len(t)):
        if abs(t[i] - t[i - 1]) < math.radians(seuil): Z[i, 0] = Z[i - 1, 1] = (t[i] * L[i - 1] + t[i - 1] * L[i]) / max(L[i] + L[i - 1], 1e-9)          # le segment court pese le plus : l'arrondi garde sa courbure, le plat reste plat
    if abs(t[0]) < math.radians(seuil): Z[0, 0] = 0.0
    return Z


def jupe(A, f, nu, P, i0, W, sec, fin, uv, ferme=False, seuil=55.0, fins=None):
    """prolonge un bord : P (n, 2) points du bord dans le plan, i0 leurs numeros dans l'amas, W leur direction vers l'exterieur ; sec = [(e, h), ...] a partir de (0, 0), e et h nombres ou tableaux (n,) ; h > 0 vers la cabine. Rend les points et les numeros du dernier rang."""
    n, m = len(P), len(sec); o = np.zeros(n); E = np.array([np.broadcast_to(np.asarray(e, float), n) for e, _ in sec]); H = np.array([np.broadcast_to(np.asarray(h, float), n) for _, h in sec]); Nu = nu(P); la = f(P + .05 * W, o) - f(P, o); la = _un(la - (la * Nu).sum(1, keepdims=True) * Nu)
    X_ = [f(P + E[q][:, None] * W, H[q]) for q in range(1, m)]; k = A.points(np.concatenate(X_)); idx = [np.asarray(i0, int)] + [k + (q - 1) * n + np.arange(n) for q in range(1, m)]; Z = np.array([_coins(np.stack([E[:, i], H[:, i]], 1), seuil) for i in range(n)]); s = np.vstack([o, np.cumsum(np.hypot(np.diff(E, axis=0), np.diff(H, axis=0)), axis=0)]); U = [uv(P + s[q][:, None] * W) for q in range(m)]
    nor = lambda q, b: -np.sin(Z[:, q, b])[:, None] * la + np.cos(Z[:, q, b])[:, None] * Nu
    i = np.arange(n if ferme else n - 1); j = (i + 1) % n
    for q in range(m - 1):
        a, b = nor(q, 0), nor(q, 1); A.faces(np.stack([idx[q][i], idx[q][j], idx[q + 1][j], idx[q + 1][i]], 1), np.stack([a[i], a[j], b[j], b[i]], 1), np.stack([U[q][i], U[q][j], U[q + 1][j], U[q + 1][i]], 1), fins[q] if fins else fin)
    return X_[-1], idx[-1]


def fond(A, i, n, fin):
    """bouche une boucle de points (cuvette, fente) par un eventail de normale n"""
    V = A.tout()[i]; c = V.mean(0); k = A.points(c); n = _un(np.asarray(n, float)); x = V[0] - c; x = _un(x - (x @ n) * n); y = np.cross(n, x); U = np.stack([(V - c) @ x, (V - c) @ y], 1); m = len(i); A.faces(np.stack([i, np.roll(i, -1), np.full(m, k)], 1), np.broadcast_to(n, (m, 3, 3)), np.stack([U, np.roll(U, -1, 0), np.zeros((m, 2))], 1), fin)


def _suites(g):
    """rangs consecutifs d'un masque circulaire : [(indices, boucle ?)]"""
    n = len(g)
    if g.all(): return [(np.arange(n), True)]
    L = []
    for i in [i for i in range(n) if g[i] and not g[i - 1]]:
        q = [i]
        while g[(q[-1] + 1) % n]: q.append((q[-1] + 1) % n)
        if len(q) > 1: L.append((np.array(q), False))
    return L


def serre_u(C, pu=1.05, pa=7.0):
    """points ajoutes sur les longs cotes d'un contour (u, a) : sans eux, un bord droit dans le plan coupe tout droit au lieu de suivre la courbe de la paroi"""
    out = []
    for p, q in zip(C, np.roll(C, -1, 0)): n = max(1, int(math.ceil(max(abs(q[0] - p[0]) / pu, abs(q[1] - p[1]) / pa) - 1e-6))); out.append(p + (q - p) * (np.arange(n) / n)[:, None])
    return np.concatenate(out)


def panneau(A, f, nu, C, trous=(), maille=(1.4, 8.0), fin=SABLE, bords=()):
    """nappe bornee par C moins les trous. bords : [(boucle, masque(P) ou None, section ou section(P), options de jupe)] ; boucle 0 = contour, 1.. = trous. Rend le dernier rang de chaque jupe."""
    uv = lambda P: np.stack([-P[:, 0], P[:, 1]], 1); P, Tr, bo, _ = T.triangule(C, trous, maille); N, U = nu(P), uv(P); k = A.points(f(P, np.zeros(len(P)))); A.faces(Tr + k, N[Tr], U[Tr], fin); R = []
    for b, garde, sec, op in bords:
        i = np.asarray(bo[b], int); Q = P[i]; W = T._dehors(Q)
        for q, ferme in _suites(np.ones(len(Q), bool) if garde is None else garde(Q)): R.append(jupe(A, f, nu, Q[q], i[q] + k, W[q], sec(Q[q]) if callable(sec) else sec, op.get("fin", fin), uv, ferme, op.get("seuil", 55.0), op.get("fins")))
    return R


def rayures(A, R, fin, seuil=38.0, vers=None, ferme=False):
    """nappe tendue sur une grille R (r rangs, n colonnes, 3) ; normales lissees avec les carreaux voisins dont l'angle reste sous le seuil ; vers(C) : direction qui dit, en gros, de quel cote est la face vue"""
    R = np.asarray(R, float); r, n, _ = R.shape; Rj = np.roll(R, -1, 1) if ferme else R[:, 1:]; Ri = R if ferme else R[:, :-1]; m = Ri.shape[1]; G = np.cross(Rj[1:] - Ri[:-1], Ri[1:] - Rj[:-1]); C = (Ri[1:] + Rj[:-1] + Ri[:-1] + Rj[1:]) / 4
    if vers is not None and (G * vers(C.reshape(-1, 3)).reshape(G.shape)).sum() < 0: G = -G
    E = np.zeros((r + 1, m + 2, 3)); E[1:-1, 1:-1] = G
    if ferme: E[1:-1, 0], E[1:-1, -1] = G[:, -1], G[:, 0]
    U = _un(G); c = math.cos(math.radians(seuil)); N = np.zeros((r - 1, m, 4, 3))
    for q, (di, dj) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        for p in (0, 1):
            for w in (0, 1): g = E[di + p:di + p + r - 1, dj + w:dj + w + m]; N[:, :, q] += g * ((U * _un(g)).sum(-1) > c)[..., None]
    k = A.points(R); I = k + np.arange(r * n).reshape(r, n); i, j = np.meshgrid(np.arange(r - 1), np.arange(m), indexing="ij"); l = (j + 1) % n; u = np.r_[0, np.cumsum(np.linalg.norm(Rj - Ri, axis=2).mean(0))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]
    A.faces(np.stack([I[i, j], I[i, l], I[i + 1, l], I[i + 1, j]], -1).reshape(-1, 4), _un(N).reshape(-1, 4, 3), np.stack([np.stack([u[j + b], v[i + a]], -1) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))], 2).reshape(-1, 4, 2), fin); return I


axe = lambda C: np.stack([-C[:, 0], 12.0 - C[:, 1], 0 * C[:, 0]], 1)          # vers le milieu de la cabine


# ================================================================== surfaces : garnitures (plan (u, a)) et plafonds (plan (x, a))
def th_x(x, a, d=D0):
    """angle de la peau sous lequel la surface de profondeur d a l'abscisse reelle x"""
    x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.asarray(a, float)); u = x.copy()
    for _ in range(6): u = u + x - np.asarray(S.toit(u, a, d))[:, 0]
    return np.asarray(S.theta_x(u, a))


XB = [(-262.6, 8.0), (-240, 8.15), (-231, 8.45), (-217, 9.08), (-205, 9.33), (-192, 9.42), (-170.9, 9.42)]          # demi-largeur du panneau central [M] : 478 mm entre les cadres, il se resserre avec le fuselage
YB = [(-262.6, 28.48), (-255, 28.63), (-250, 28.78), (-245, 29.02), (-242.4, 29.17), (-240, 29.36), (-236, 29.65), (-231, 29.90), (-217, 30.45), (-200, 31.08), (-184, 31.60), (-170.9, 31.85)]          # hauteur de son bord : 8 a 9 mm sous la garniture
XE = [(-172.5, 9.42), (-170.9, 9.42), (-168, 9.85), (-165, 10.2), (-162, 10.65), (-160, 10.95), (-158, 11.3), (-155, 11.8), (-152, 12.1), (-150, 12.2), (-147, 12.35), (-143, 12.25), (-139, 12.0), (-136, 11.95), (-134, 12.13), (-132, 12.3)]          # bord du plafond d'entree et du poste : un S, du panneau central au cadre du poste [M] N960MR
Y0 = [(-172.5, 33.11), (-170.9, 33.09), (-167, 33.05), (-163, 32.95), (-159, 32.72), (-155, 32.40), (-152.5, 32.19), (-150.5, 32.095), (-149, 32.08), (-147, 32.09), (-144, 32.18)]
CH = [(-172.5, 1.06), (-170.9, 1.06), (-167, .99), (-163, .97), (-159, .84), (-155, .63), (-152.5, .39), (-150.5, .20), (-147, .04), (-145, 0), (-130, 0)]          # fleche du plafond d'entree
A_PAN, A_BASC = -170.9, -144.5                      # bord avant du panneau central ; en avant de A_BASC la garniture passe devant le plafond, en arriere c'est le plafond qui descend devant elle
x_b, y_b, x_e = (lambda a: doux(a, XB)), (lambda a: doux(a, YB)), (lambda a: doux(a, XE))


def y_pan(x, a): b = x_b(a); return y_b(a) + 1.08 * (b / 9.42) ** 2 * (1 - (np.asarray(x, float) / b) ** 2)


def y_ent(x, a):
    """plafond d'entree, raccorde au plafond plan du poste : au-dela de a = -148,6 sa hauteur est exactement celle de la 0.7.0, ou posent la sonde, les fentes et les plaquettes du poste"""
    a = np.asarray(a, float); w = _pas((a + 150.6) / 2.0); return doux(a, Y0) * (1 - w) + CA.y_plaf(np.zeros(np.shape(a)), a) * w - doux(a, CH) * (np.asarray(x, float) / x_e(a)) ** 2


def plafond_f(y):
    """(f, nu) d'un plafond donne par sa hauteur y(x, a)"""
    def nu(P): e = .03; x, a = P[:, 0], P[:, 1]; return _un(np.stack([(y(x + e, a) - y(x - e, a)) / (2 * e), -np.ones(len(P)), (y(x, a + e) - y(x, a - e)) / (2 * e)], 1))
    return (lambda P, h: np.stack([P[:, 0], y(P[:, 0], P[:, 1]), P[:, 1]], 1) + np.asarray(h, float).reshape(-1, 1) * nu(P)), nu


def pose(y, x, a, r):
    """repere ajuste sur un plafond dans un disque de rayon r : Z vers le plancher, X vers la gauche, Y vers le nez, sorti juste assez pour que le bombe ne mange pas le bord"""
    b = np.linspace(0, 2 * math.pi, 24, endpoint=False); X_, A_ = np.r_[x, x + r * np.cos(b), x + .5 * r * np.cos(b)], np.r_[a, a + r * np.sin(b), a + .5 * r * np.sin(b)]; Y_ = y(X_, A_); k = np.linalg.lstsq(np.stack([np.ones(len(X_)), X_ - x, A_ - a], 1), Y_, rcond=None)[0]
    n = np.array([k[1], -1.0, k[2]]); n /= np.linalg.norm(n); o = np.array([x, k[0], a]); return X.repere(o + n * max(0.0, float(((np.stack([X_, Y_, A_], 1) - o) @ n).max())), n, (1, 0, 0))


# ================================================================== garnitures hautes
BORD, FENTE = .068, .035                           # arrondi de bord des panneaux de garniture ; demi-largeur des joints (1,8 mm en tout)
JOINT = [(0, 0), (.040, -.012), (BORD, -.060), (BORD + .002, -.25)]
PIED = [(0, 0), (.030, -.026), (.062, -.012), (.105, .040), (.185, .072), (.270, .055), (.335, .004), (.365, -.060), (.370, -.24)]          # bourrelet couche au pied de la garniture, 8 mm de haut, 2 mm devant elle, apres un fin sillon [P] N960MR 08, Daher 11
H_PIED = .38                                       # le plan de la garniture s'arrete a cette hauteur au-dessus de la tablette ; le bourrelet finit a .01 d'elle
A_JO, A_FI, A_PO = -150.0, -239.2, -197.2          # joint avec la garniture du poste ; bout arriere, sous l'arche ; joint au-dessus de la porte
A_IA, A_IB, Y_IS = -171.2, -193.92, 28.4           # joints qui montent de part et d'autre de l'issue ; hauteur ou ils passent sous le bord de sa garniture mobile
TRAPPES = {G_: ([(11.80, -185.45), (16.20, -185.0), (16.05, -192.75), (11.95, -193.15)], (.75, 1.0, 1.0, .75)), D_: ([(-11.50, -208.95), (-16.20, -208.65), (-16.08, -216.70), (-11.50, -216.95)], (.75, 1.0, 1.0, .75))}          # trappes des masques : coins (x reel, a) [M] N960MR, trois vues ; 209 x 133 mm


def _haut(k, x, a): a = np.broadcast_to(np.asarray(a, float), np.shape(np.atleast_1d(x))); return k.de_theta(np.stack([th_x(x, a), a], 1))


def _contour(av, ar, bas, haut, plus=(), uc=None, pa=6.0, pu=1.05):
    """contour (u, a) entre un bord avant et un bord arriere, et entre les lignes u = bas(a) et u = haut(a). Un bord donne par (a en haut, a en bas) fait un decrochement sur la ligne u = uc(a)."""
    un = lambda g, a: float(g(np.array([a]))[0]); seg = lambda u0, u1, a: np.stack([np.linspace(u0, u1, max(2, int(math.ceil(abs(u1 - u0) / pu)) + 1)), np.full(max(2, int(math.ceil(abs(u1 - u0) / pu)) + 1), a)], 1)
    def cote(a): h, b = a if isinstance(a, tuple) else (a, a); return seg(un(bas, b), un(haut, h), b) if h == b else np.concatenate([seg(un(bas, b), un(uc, b), b), seg(un(uc, h), un(haut, h), h)])
    def ligne(a0, a1, g, plus=()): a = np.unique(np.r_[np.linspace(a0, a1, max(2, int(math.ceil(abs(a1 - a0) / pa)) + 1)), [q for q in plus if min(a0, a1) + .3 < q < max(a0, a1) - .3]])[::-1]; return np.stack([g(a), a], 1)
    p0, p1 = cote(av), cote(ar); return np.concatenate([ligne(p0[0, 1], p1[0, 1], bas), p1[1:], ligne(p0[-1, 1], p1[-1, 1], haut, plus)[::-1][1:], p0[::-1][1:-1]])


def garnitures():
    """habillage clair, de la tablette au plafond, en panneaux separes par des joints fins ; fond sombre derriere chaque joint. Rend (garnitures, trappes, lignes des joncs, lignes de couture)"""
    import pieces_fus_vitrage as VI
    O, TR, JO, CO = {}, Amas(), [], []; al, e = CA.allege, BORD + FENTE; sur = lambda a0: (lambda P: np.abs(P[:, 1] - a0) < 1e-6)
    for c, n in ((G_, "G"), (D_, "D")):
        k = T.Carte(60 * c); A = O[n] = Amas(); f = lambda P, h, k=k: k.point(P, D0 - np.broadcast_to(np.asarray(h, float), len(P))); nu = lambda P, k=k: -k.normale(P)
        u_y = lambda y, c=c, k=k: (lambda a: k.flanc(np.stack([a, np.broadcast_to(np.asarray(y(a) if callable(y) else y, float), len(a))], 1), c)[:, 0]); u_tab = u_y(lambda a: y_tab(a) + H_PIED)
        u_h = lambda a, c=c, k=k: _haut(k, c * np.where(a < A_PAN - .3, x_b(a) - .9, x_e(a) - .7), a)[:, 0]          # limite haute, en abscisse reelle : cachee au-dessus du panneau central, puis au-dessus du plafond d'entree
        pan = lambda C, trous, bords: panneau(A, f, nu, serre_u(C), trous, (1.35, 8.5), SABLE, bords); TH = lambda h: VI.trou_garniture(k, h, 0.0); joint = lambda *m: (0, lambda P: np.any([g(P) for g in m], axis=0), JOINT, {}); pied = (0, lambda P: np.abs(P[:, 0] - u_tab(P[:, 1])) < 1e-4, PIED, {})
        q, ray = TRAPPES[c]; q = np.array(q); tr = T.direct(serre_u(T.arrondi(_haut(k, q[:, 0], q[:, 1]), ray, .32))); tj = T.decale(tr, e); plus = (A_PAN, A_PAN - .4, -168, -165, -162, -158, -155)
        if c > 0:
            H = CA.ouverture(k, "cabine"); pan(CA.retire(_contour(A_JO - e, A_PO + e, u_tab, u_h, plus), H), [TH("F1"), TH("F2"), tj], [joint(sur(A_JO - e), sur(A_PO + e)), pied, (3, None, JOINT, {})])
            pan(CA.retire(_contour(A_PO - e, A_FI, u_y(25.0), u_h), H), [], [joint(sur(A_PO - e))])
            JO.append((f, nu, A_PO, float(u_h(np.array([A_PO]))[0]) - .55, float(u_y(30.6)(np.array([A_PO]))[0]) - .3)); CO += [(f, nu, A_JO - .55, u_y(10.7), u_h), (f, nu, A_JO + .55, u_y(10.9), u_h), (f, nu, A_PO + .42, u_y(30.8), u_h), (f, nu, A_PO - .42, u_y(30.8), u_h)]; fonds = [(A_PO, 30.2)]
        else:
            H = al(VI.coupe_garniture_issue(k)); uc = u_y(Y_IS)
            pan(CA.retire(_contour(A_JO - e, (A_IA + e, -172.95), u_tab, u_h, plus, uc), H), [TH("R1")], [pied, joint(sur(A_IA + e))])
            pan(CA.retire(_contour((A_IB - e, -192.2), A_FI, u_tab, u_h, (), uc), H), [TH("R3"), TH("R4"), tj], [pied, joint(sur(A_IB - e)), (3, None, JOINT, {})])
            pan(CA.retire(_contour(A_IA - e, A_IB + e, u_y(Y_IS + .15), u_h), H), [], [joint(sur(A_IA - e), sur(A_IB + e))])
            JO.append((f, nu, A_IB, float(u_h(np.array([A_IB]))[0]) + .55, float(u_y(10.32)(np.array([A_IB]))[0]))); CO += [(f, nu, A_IA + .42, u_y(10.7), u_h), (f, nu, A_IA - .42, uc, u_h), (f, nu, A_IB + .42, uc, u_h), (f, nu, A_IB - .42, u_y(10.7), u_h)]; fonds = [(A_IA, Y_IS - .3), (A_IB, Y_IS - .3)]
        # panneau du poste : il passe derriere le plafond jusqu'a A_BASC ; en avant il finit en rebord roule devant lui
        a = np.linspace(-109.0, A_JO + e, 9); A1 = A_BASC - .8; h1 = np.array([-112.0, -118.0, -124.0, -128.5, -131.0, -132.4, -133.8]); h2 = np.linspace(-134.4, A1 + .01, 9); h3 = np.array([A1 - .01, -147.4, A_JO + e]); H2 = _haut(k, c * (x_e(h2) + .10), h2); H3 = _haut(k, c * (x_e(h3) - .7), h3); B = k.flanc(np.stack([a, CA.y_ligne(a)], 1), c); m = int(math.ceil(abs(H3[-1, 0] - B[-1, 0]) / 1.05))
        C = np.concatenate([B, np.stack([np.linspace(B[-1, 0], H3[-1, 0], m + 1), np.full(m + 1, A_JO + e)], 1)[1:-1], H3[::-1], H2[::-1], k.dessus(np.stack([c * CA.x_pan(h1), h1], 1))[::-1], k.flanc(np.array([(-109.0, 20.0)]), c)]); C = CA.retire(C, CA.ouverture(k, "pare_brise_g" if c > 0 else "pare_brise_d"))
        if c > 0: C = CA.retire(C, al(F.dans(k, "pilote", F.BORD_GARNI + .1)))
        pan(C, [] if c > 0 else [VI.trou_droite(k, 0.0)], [joint(sur(A_JO + e)), (0, lambda P: np.linalg.norm(P[:, None] - H2[None], axis=2).min(1) < 1e-6, [(0, 0), (.035, -.012), (.062, -.045), (.070, -.10), (.070, -.85)], {})])
        # fond sombre des joints, 9 mm de recouvrement de part et d'autre
        for a0, y0 in fonds: u = np.linspace(float(u_y(y0)(np.array([a0]))[0]), float(u_h(np.array([a0]))[0]), 6); rayures(A, np.stack([f(np.stack([u, np.full(6, a0 + s)], 1), -.235) for s in (-.36, .36)], 1), SOMBRE, vers=axe)
        # trappe des masques : couvercle affleurant a bord roule, fond sombre plus large que le joint
        panneau(TR, f, nu, T.decale(tr, -e), (), (1.35, 4.0), SABLE, [(0, None, JOINT, {})]); rayures(TR, np.stack([f(T.decale(tr, s), -.24) for s in (.40, -.40)]), SOMBRE, vers=axe, ferme=True)
    return O, TR, JO, CO


def joncs(JO):
    """jonc creme en relief sur les joints qui encadrent la porte et l'issue [P] Daher, N960MR"""
    p = Piece()
    for f, nu, a0, u0, u1 in JO: n = max(3, int(abs(u1 - u0) / 1.0)); P = np.stack([np.linspace(u0, u1, n + 1), np.full(n + 1, a0)], 1); p += RB.ruban(f(P, -.03), nu(P), "passepoil_clair", section=RB.demi_rond(.115, 5, 170))
    p.sens = True; return p


def coutures(CO):
    """surpiqure ton sur ton le long des joints verticaux"""
    p = Piece()
    for f, nu, a0, bas, haut in CO: a = np.array([a0]); u0, u1 = float(bas(a)[0]), float(haut(a)[0]); n = max(3, int(abs(u1 - u0) / 1.1)); P = np.stack([np.linspace(u0, u1, n + 1), np.full(n + 1, a0)], 1); p += RB.ruban(f(P, 0.0), nu(P), "couture_claire", leve=.004)
    p.sens = True; return p


# ================================================================== plafond
VENTS = [(7.25, -184.4), (6.98, -217.2)]           # bouches d'air du panneau central, (|x|, a) [M] ; R = 49 mm
VENTS_POSTE = (7.5, -140.4)                        # la meme bouche au-dessus de chaque pilote [M] photo 01
PLAF = (7.3, -164.8)                               # plafonniers d'entree, 102 mm [M]
CASQUES = (6.35, -233.0)                           # porte-casques, 80 mm [M]
FENTES = (-205.0, -208.3)                          # deux fentes noires, 40 x 12 mm [M]
POCHES = (8.05, -154.9)                            # cuvettes creme de l'entree, 79 mm de large [M], 66 mm de long [M +-15 mm]
R_V, R_P, R_C = 1.93, 2.0, 1.575
rond = lambda x, a, r, n: np.array([(x + r * math.cos(b), a + r * math.sin(b)) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)])
carre = lambda x, a, l, h, r, pas: T.arrondi([(x + l / 2, a + h / 2), (x - l / 2, a + h / 2), (x - l / 2, a - h / 2), (x + l / 2, a - h / 2)], r, pas)


_fond = lambda a: ipl(a, [(-263, -3.15), (-242.5, -3.15), (-242.2, -2.98), (-238.6, -3.02), (-238.2, -2.6), (-170, -2.6)])          # profondeur de la surface qui passe au-dessus du bord du panneau : garniture, arche, paroi de soute


def _ecart(a):
    """espace entre le bord du panneau central et ce qui passe derriere lui (garniture, arche, paroi de soute)"""
    a = np.asarray(a, float); return CA.y_toit(x_b(a) + .10, a, _fond(a)) - y_b(a)


def plafonds():
    """panneau central suspendu, plafond d'entree en S et plafond du poste, ressaut du coffret jusqu'au pare-brise"""
    A = Amas(); f, nu = plafond_f(y_pan); r = .27; b0 = A_PAN - r; mince = lambda a: np.clip((_ecart(a) - .07) / .195, .3, 1)          # derriere l'arche le panneau frole la paroi : son bord s'amincit
    a = np.array([-262.2, -256, -250, -246, -242.4, -239, -235, -229, -223, -217, -211, -205, -198, -191, -184, -177]); X_ = x_b(a) - r; t = np.linspace(-1, 1, 17)[1:-1]; xf, xr = float(x_b(np.array([b0]))[0]) - r, X_[0]; co = lambda s: [(s * xf, b0 - .42), (s * (xf - .06), b0 - .20), (s * (xf - .20), b0 - .06), (s * (xf - .42), b0)]          # petits arrondis des deux coins avant
    C = np.concatenate([np.stack([X_, a], 1), co(1), np.stack([-(xf - .42) * t, np.full(15, b0)], 1), co(-1)[::-1], np.stack([-X_, a], 1)[::-1], np.stack([xr * t, np.full(15, a[0])], 1)])
    trous = [rond(s * x, b, 1.80, 28) for x, b in VENTS for s in (1, -1)] + [carre(0, b, 1.57 + .22, .5 + .22, .16, .14) for b in FENTES]
    bord = lambda P: [(x, h * np.where(np.abs(P[:, 0]) > x_b(P[:, 1]) - r - .05, mince(P[:, 1]), 1.0)) for x, h in ((0, 0), (.115, -.010), (.200, -.042), (.248, -.092), (.265, -.150), (.250, -.195))]
    R = panneau(A, f, nu, C, trous, (1.75, 8.5), SABLE, [(0, None, bord, dict(seuil=62))] + [(5 + i, None, [(0, 0), (.030, .020), (.065, .022), (.095, -.006), (.105, -.060), (.112, -.30)], dict(fins=[SABLE] * 4 + ["noir_mat"])) for i in range(2)])
    for _, i in R[-2:]: fond(A, i, (0, -1.0, 0), "noir_mat")
    # plafond d'entree et du poste
    f, nu = plafond_f(y_ent); r = .295; a1 = np.array([-172.3, -170.9, -169, -167, -165, -163, -161, -159, -157, -155, -153, -151, -149, -147, -145.6, A_BASC]); a2 = np.array([A_BASC + .02, -142, -139, -136, -134, CA.A_HAUT]); Xg = np.r_[x_e(a1) - r, x_e(a2) + .5]; a = np.r_[a1, a2]; t = np.linspace(-1, 1, 13)[1:-1]
    C = np.concatenate([np.stack([Xg, a], 1), np.stack([-Xg[-1] * t, np.full(11, a[-1])], 1), np.stack([-Xg, a], 1)[::-1], np.stack([Xg[0] * t, np.full(11, a[0])], 1)]); fl = np.concatenate([np.stack([s * (x_e(a1) - r), a1], 1) for s in (1, -1)])
    def flanc(P): x = x_e(P[:, 1]); m = np.maximum(CA.y_toit(x, P[:, 1], D0) - y_ent(x, P[:, 1]), 0) + .16; return [(0, 0), (.12, -.012), (.21, -.045), (.268, -.098), (.290, -.160), (.295, -np.maximum(m, .24))]
    R = panneau(A, f, nu, C, [rond(s * PLAF[0], PLAF[1], 1.88, 28) for s in (1, -1)] + [rond(s * VENTS_POSTE[0], VENTS_POSTE[1], 1.80, 24) for s in (1, -1)] + [carre(s * POCHES[0], POCHES[1], 3.1, 2.6, .55, .22) for s in (1, -1)], (1.75, 5.0), SABLE,
                [(0, lambda P: np.linalg.norm(P[:, None] - fl[None], axis=2).min(1) < 1e-6, flanc, dict(seuil=62))] + [(5 + i, None, [(0, 0), (.030, -.010), (.200, -.150), (.235, -.47), (.300, -.545), (.42, -.575)], dict(seuil=38)) for i in range(2)])          # levre en biseau, puis paroi
    for _, i in R[-2:]: fond(A, i, (0, -1.0, 0), SABLE)
    # ressaut ou est pose le coffret, puis bandeau jusqu'au bord du pare-brise : trace de la 0.7.0
    Xr, Yr = CA._rangs([CA.A_HAUT]); u = np.array([q[0] for q in CA.P_POS]); s = np.array([0, .33, .67, 1.0]); X4 = u * np.asarray(CA.x_pan(CA.A_BAS + 5 * s))[:, None]; Ae = CA.bord_pb(X4.ravel()).reshape(4, 8); A4 = CA.A_BAS + s[:, None] * (Ae - CA.A_BAS); h = np.asarray(S.toit(X4.ravel(), Ae.ravel(), -2.5))[:, 1].reshape(4, 8); k = np.asarray(S.toit(X4.ravel(), A4.ravel(), -2.42))[:, 1].reshape(4, 8); b = np.where(u < .93, 29.98, np.where(u < .98, 30.20, k[0]))
    G = np.array([np.stack([Xr[0], Yr[0], np.full(8, CA.A_HAUT)], 1)] + [np.stack([X4[i], np.where(u < .98, b * (1 - s[i]) + h[i] * s[i], k[i]), A4[i]], 1) for i in range(4)]); rayures(A, np.concatenate([(G * [-1, 1, 1])[:, :0:-1], G], 1), SABLE, 35, axe)
    return A


def rubans_lumineux():
    """un ruban de diodes de chaque cote du panneau central [P] Daher, N960MR : le diffuseur ferme l'espace au-dessus du bord du panneau, puis longe la garniture sur 7 mm ; c'est la ligne claire qu'on voit de toute la cabine"""
    p = Piece(); a = np.array([-261.9, -256, -250, -246, -243.0, -242.3, -238.7, -238.1, -235, -229, -223, -217, -211, -205, -198, -191, -184, -177, -171.6]); e = _ecart(a); z = np.clip((e - .07) / .195, .3, 1) * .185; n = len(a)
    for c in (G_, D_):
        g = lambda dx: CA.y_toit(x_b(a) + dx, a, _fond(a)) - y_b(a); R = np.stack([np.stack([c * (x_b(a) + dx), y_b(a) + y, a], 1) for dx, y in ((-.035, z), (.30, g(.30) - .035), (.56, g(.56) - .040), (.60, g(.60) + .02))]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R[1], axis=0), axis=1))]; Q, U = [], []
        for i in range(3):
            for j in range(n - 1): q = (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j); w = [(L[j], i * .1), (L[j + 1], i * .1), (L[j + 1], i * .1 + .1), (L[j], i * .1 + .1)]; Q.append(q if c > 0 else q[::-1]); U.append(w if c > 0 else w[::-1])
        V = R.reshape(-1, 3); q = Q[0]; g = np.cross(V[q[2]] - V[q[0]], V[q[3]] - V[q[1]])
        if g[0] * c < 0: Q, U = [w[::-1] for w in Q], [w[::-1] for w in U]                               # tourne vers le dehors et vers le bas
        p += Piece().ajoute(V, Q, U, "eclairage")
    return p


def bouche(M, inc, az, n=1.0):
    """bouche d'air orientable a liseuse en anneau [P] N960MR, Daher : bord noir mat, lunette noire brillante, anneau lumineux conique, cuvette, rotule noire a buse. Rend (bouche, anneau lumineux)"""
    q = lambda v: 2 * int(round(v * n / 2)); p = revolution([(-.02, R_V), (.050, R_V - .030), (.042, 1.705), (-.004, 1.665)], q(40), "noir_brillant", fins=["noir_mat", "noir_brillant", "noir_brillant"]).T(M) + revolution([(-.135, 1.335), (-.60, 1.02)], q(24), "noir_mat").T(M)
    l = revolution([(-.004, 1.665), (-.135, 1.335)], q(32), "eclairage").T(M); B = M @ tra(0, 0, -.72) @ rot("Z", az) @ rot("X", inc)
    return p + revolution([(.18, .935), (.56, .770), (.735, .610), (1.055, .592), (1.050, .485), (.70, .440), (.70, 0)], q(22), "noir_brillant", fins=["noir_brillant"] * 4 + ["noir_mat"] * 2).T(B), l


def plafonnier(M, r, n):
    """plafonnier rond [M] N960MR, F-HAHF : cerclage poli, large anneau lumineux, disque central mat. Rend (cerclage et disque, anneau lumineux)"""
    q = .62 * r; return revolution([(-.02, r), (.055, r - .004), (.095, r - .060), (.070, r - .130), (-.01, r - .150)], n, "inox_poli").T(M) + revolution([(.035, q), (.076, q - .030), (.086, 0)], n - 8, "plastique_blanc").T(M), revolution([(-.01, r - .150), (.035, r - .33), (.045, q)], n - 8, "eclairage").T(M)


def porte_casque(M):
    """crochet a casque [M] N960MR, [P] Daher : disque noir bombe de 80 mm, presque au ras du plafond, palette rabattue dans sa cuvette, une vis"""
    p = revolution([(-.02, R_C), (.070, R_C), (.125, 1.530), (.165, 1.43)], 40, "plastique_noir").T(M); C, t = rond(0, 0, 1.43, 40), T.direct(np.array(X.rect(1.02, 1.30, .14, .10, -.12, 30), float)); P, Tr, _, _ = T.triangule(C, [t], (9.0, 9.0)); m = len(t); i = np.arange(m); j = (i + 1) % m
    Tr = np.array([f if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) > 0 else f[::-1] for f in Tr]); p += Piece().ajoute(np.c_[P, np.full(len(P), .165)], [tuple(f) for f in Tr], [[tuple(P[k]) for k in f] for f in Tr], "plastique_noir").T(M)          # dessus ajoure
    V = np.concatenate([np.c_[t, np.full(m, .165)], np.c_[t, np.full(m, .025)]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(t, -1, 0) - t, axis=1))]; p += Piece().ajoute(V, [(b, b + m, a + m, a) for a, b in zip(i, j)] + [tuple(range(m, 2 * m))], [[(s[a + 1], 9.0), (s[a + 1], 9.14), (s[a], 9.14), (s[a], 9.0)] for a in i] + [[(q[0] + 4, q[1]) for q in t]], "noir_mat").T(M)          # cuvette
    H = M @ tra(.10, -.02, .085); return p + X.bloc(X.rect(.70, .96, .10, 0, 0, 30), -.05, .050, .025, "noir_satin", bas=0).T(H) + X.bloc(X.rect(.70, .20, .07, 0, -.44, 30), .02, .125, .035, "noir_satin", bas=0).T(H) + tige(-.49, .49, .062, 10, "inox").T(M @ tra(.10, .47, .115) @ rot("Y", 90)) + revolution([(.165, .115), (.187, .100), (.191, 0)], 12, "inox").T(M @ tra(-.95, .35, 0))


def equipements():
    """bouches d'air a liseuse, plafonniers d'entree et de soute, porte-casques ; repartis en pieces noires et polies, lumiere, crochets"""
    p, l, q = Piece(), Piece(), Piece(); FEUX[:] = []; G = lambda s: "G" if s > 0 else "D"
    def feu(nom, M, z=.45): o = M @ np.array([0, 0, z, 1.0]); FEUX.append(dict(nom="CABINE_FEU_" + nom, genre="cabine", p=tuple(float(v) for v in o[:3]), dir=tuple(float(v) for v in M[:3, 2]), piece="CABINE_PLAFONNIERS"))
    OR = {(0, 1): (17, 25), (0, -1): (21, -40), (1, 1): (14, 160), (1, -1): (19, 205)}                 # chaque buse est restee comme le dernier passager l'a laissee
    for i, (x, a) in enumerate(VENTS):
        for s in (1, -1): u, v = bouche(pose(y_pan, s * x, a, R_V), *OR[i, s]); p += u; l += v
    for s in (1, -1):
        M = pose(y_ent, s * VENTS_POSTE[0], VENTS_POSTE[1], R_V); u, v = bouche(M, 16, 180 + 12 * s, .7); p += u; l += v; feu("POSTE_" + G(s), M)
        M = pose(y_ent, s * PLAF[0], PLAF[1], R_P); u, v = plafonnier(M, R_P, 40); p += u; l += v; feu("ACCES_" + G(s), M)
        y, a = np.array([17.5]), np.array([-257.0]); M = X.repere(np.asarray(S.flanc(y, a, s, float(CA.d_soute(17.5, -257.0)))).reshape(3), -np.asarray(S.normale(np.asarray(S.theta_y(y, a, s)).reshape(1), a)).reshape(3), (0, 0, 1)); u, v = plafonnier(M, 1.35, 32); p += u; l += v; feu("SOUTE_" + G(s), M)
        q += porte_casque(pose(y_pan, s * CASQUES[0], CASQUES[1], R_C) @ rot("Z", 0 if s > 0 else 180))
    return p, l + rubans_lumineux(), q


# ================================================================== arche de la soute
def _arche(p):
    """section de l'arche, de l'avant vers l'arriere, (a, d) : pied et gorge douce, nervure arrondie de 24 mm qui avance de 10 mm, puis bandeau en retrait jusqu'au trait sombre du bout [P] Daher. p = (crete a, crete d, bandeau d, bout arriere a, pied a, pied d, bout arriere d)"""
    c, dc, db, f, a0, dp, dr = p; w = min(1.0, (c - f) / 3.12); s = min(1.0, (a0 - c) / .95); k = min(1.0, (db - dc) / .39)
    return [(a0, dp + .16), (a0, dp - .05), (a0 - .035 * s, dp - .10), (a0 - .26 * s, dp - .17), (c + .56 * s, dp + .45 * (dc - dp)), (c + .47 * s, dc + .24 * k), (c + .34 * s, dc + .090 * k), (c + .14 * s, dc + .012 * k), (c - .10 * w, dc + .006 * k), (c - .28 * w, dc + .072 * k), (c - .39 * w, dc + .20 * k),
            (c - .425 * w, db + .02), (c - .48 * w, db), (f + .14 * w, db), (f + .035 * w, db + .014), (f, db + .06), (f, dr)]


def arche():
    """arche du cadre C13bis [P] N960MR, Daher : de la tablette au bord du panneau central a droite, du bord du panneau a la crete de l'encadrement de porte a gauche ; sa nervure est coupee net au ras du ruban lumineux, qui passe devant elle"""
    A = Amas(); R, D, a0 = -239.30, -242.42, np.array([-240.0]); de_x = lambda x: float(np.asarray(S.theta_x(np.array([x]), a0)).reshape(-1)[0]); F_, U = (D, -238.35, -2.60, -3.02), (R, -2.90, -2.88, D, -238.35, -2.60, -2.86)
    haut = [(13.4, (R, -3.72, -3.33) + F_), (12.2, (R, -3.70, -3.31) + F_), (11.0, (R, -3.62, -3.23) + F_), (10.2, (R, -3.52, -3.13) + F_), (9.98, (R, -2.97, -2.94, D, -238.35, -2.60, -2.90)), (8.0, U)]          # (|x| de la peau, section)
    gauche = [(19.9, (-240.45, -3.02, -2.86, -241.30, -240.05, -2.86, -2.5)), (18.3, (-240.30, -3.50, -3.28, -241.80, -239.84, -2.84, -2.7)), (16.4, (-239.95, -3.70, -3.34, -242.15, -239.35, -2.80, -2.85)), (14.4, (-239.52, -3.74, -3.36, -242.40, -238.80, -2.76, -2.98)), (12.9, (-239.32, -3.73, -3.33, D, -238.42, -2.66, -3.02))] + haut[1:]
    coupe = lambda x, t: tuple(float(np.interp(-x, [-q[0] for q in t], [q[1][i] for q in t])) for i in range(7)); fin = [12.2, 11.6, 11.0, 10.2, 9.98, 8.0]
    dr = [(float(np.asarray(S.theta_y(np.array([v]), a0, D_)).reshape(-1)[0]), (R, -3.72, -3.33, D, -238.35, -2.60, float(min(-2.2, max(-3.02, CA.d_soute(v, -243.0) + .12))))) for v in np.linspace(9.9, 24.0, 12)]; x0 = abs(float(np.asarray(S.point(np.array([dr[-1][0]]), a0, 0.0)).reshape(-1)[0]))
    dr += [(de_x(-x), coupe(x, haut)) for x in np.r_[np.linspace(x0, 12.9, 9)[1:], fin]]; ga = [(de_x(x), coupe(x, gauche)) for x in np.r_[np.linspace(19.9, 12.9, 10), fin]]
    for Q in (dr, ga): P = np.array([_arche(q) for _, q in Q]); m, n, _ = P.shape; rayures(A, np.asarray(S.point(np.repeat([q[0] for q in Q], n), P[..., 0].ravel(), P[..., 1].ravel())).reshape(m, n, 3), SABLE, 42, axe)
    return A


COUPELLE = (13.70, -240.88, {G_: -3.36, D_: -3.33})          # centre (|x| reel, a) et profondeur du bandeau de l'arche a cet endroit ; y 26,5 [M] N960MR
BOUT = np.array([13.45, 26.50, -240.35])                      # bout de la tige qui tient l'anneau du filet : constante COUPE de `pieces_fus_cabine_meubles.py`


def coupelles():
    """coupelles claires ou s'accroche la sangle haute du filet, sur le bandeau de l'arche, juste derriere sa nervure [P] Daher, [M] N960MR : ovale de 107 x 56 mm qui epouse la courbe de l'arche, bourrelet rond et cuvette ; embase chromee ou arrive la tige de l'anneau"""
    p, q = Piece(), Piece(); x0, a0, D_c = COUPELLE; a = np.array([a0]); un = lambda P: np.asarray(P, float).reshape(-1, 3)
    for c in (G_, D_):
        d = D_c[c]; th = th_x(np.array([c * x0]), a, d); o, n = un(S.point(th, a, d))[0], -un(S.normale(th, a))[0]; M = X.repere(o, n, (0, 0, 1)); t = (un(S.point(th + 1e-3, a, d))[0] - o) / 1e-3; pas = 1 / float(t @ M[:3, 1])          # radians par pouce le long de l'arche
        r = revolution([(-.09, 1.0), (.060, 1.0), (.140, .955), (.172, .870), (.135, .770), (.060, .62), (.040, 0)], 30, SABLE); v = r.v.copy(); r.v = un(S.point(th[0] + 2.10 * v[:, 1] * pas, a0 + 1.10 * v[:, 0], d - v[:, 2])); p += r
        b = BOUT * [c, 1, 1]; h = float((b - o) @ n); q += revolution([(-.02, .335), (.070, .335), (.095, .300), (.095, .230), (max(h, .16), .21), (max(h, .16), 0)], 16, "inox").T(X.repere(b - h * n, n, (0, 0, 1)))
    return p, q


# ================================================================== assemblage
def etiquettes(tailles):
    """marquages des parois et du plafond ; les images viennent de dessins_fus_cabine_parois.py"""
    DECORS[:] = []

    def e(nom, sur, M, lib, ref="[M] N960MR", **k): l, h = tailles[nom]; DECORS.append(dict(nom=nom, sur="CABINE_" + sur, o=tuple(float(v) for v in M[:3, 3]), n=tuple(float(v) for v in M[:3, 2]), x=tuple(float(v) for v in M[:3, 0]), l=l, h=h, libelle=lib, ref=ref, **k))
    for c, n in ((G_, "g"), (D_, "d")): q = np.array(TRAPPES[c][0]).mean(0); a = q[1:]; th = th_x(q[:1], a); e("oxygene_" + n, "TRAPPES_OXYGENE", X.repere(np.asarray(S.point(th, a, D0)).reshape(3), -np.asarray(S.normale(th, a)).reshape(3), (0, 0, c)), "OXYGEN MASKS : trappe des masques des passagers", "[O] plaquette n° 27, [M] N960MR")
    e("rangee", "GARNI_HAUT_D", CA.m_paroi(10.95, -198.35, -1), "Tablette rangée au décollage et à l'atterrissage : plaquette n° 12", "[O] [P]"); e("defense_fumer", "GARNI_HAUT_G", CA.m_paroi(12.0, -183.4, 1), "Interdiction de fumer : plaquette n° 11", "[O] [M] F-HAHF")
    for s, n in ((1, "g"), (-1, "d")): e("poids_" + n, "PLAFOND", pose(y_pan, s * CASQUES[0], CASQUES[1], R_C) @ tra(0, 1.50, 0), "Charge maximale du crochet à casque")


def pieces():
    import dessins_fus_cabine_parois as DE
    L = []; gar, ciel = dict(detail="GARNITURE", densite=.5), dict(detail="CIEL", densite=.5)          # parois en cuir enduit, plafond en tissu plus fin [P] Daher 17

    def aj(p, nom, lib, ref="[M] [P]", ec=(0, 0, 0), angle=None, **k):
        if angle: p.sens = True; p.angle = angle
        L.append(dict(p=p, nom="CABINE_" + nom, os_="FUSELAGE", libelle=lib, ref=ref, eclate=ec, ouvert=1, **dict(dict(atlas="C"), **k)))
    O, TR, JO, CO = garnitures()
    for n, c, t in (("G", 1, "gauche"), ("D", -1, "droite")): aj(O[n].objet("CABINE_GARNI_HAUT_" + n), "GARNI_HAUT_" + n, "Garniture claire de la paroi %s, de la tablette au plafond" % t, ec=(c * 10, 4, 0), **gar)
    aj(TR.objet("CABINE_TRAPPES_OXYGENE"), "TRAPPES_OXYGENE", "Trappes des masques à oxygène des passagers, fermées", ec=(0, 3, 0), **gar)
    aj(plafonds().objet("CABINE_PLAFOND"), "PLAFOND", "Panneau central du plafond, plafond d'entrée et du poste", ec=(0, 10, 0), **ciel); aj(arche().objet("CABINE_ARCHE"), "ARCHE", "Arche claire à l'entrée de la soute arrière", ec=(0, 6, -4), **gar)
    p, l, q = equipements(); aj(p, "BOUCHES_AIR", "Bouches d'air orientables à liseuse, cerclages des plafonniers", ec=(0, 8, 0), angle=40, densite=.9); aj(l, "PLAFONNIERS", "Rubans lumineux, liseuses en anneau et plafonniers de la cabine et de la soute", ec=(0, 7, 0), angle=40, atlas="L"); u, v = coupelles(); aj(q + v, "PORTE_CASQUES", "Crochets à casque rabattables du plafond, embases chromées du filet", ec=(0, 8, 0), angle=40, densite=.9)
    aj(u, "COUPELLES_FILET", "Coupelles claires de l'arche, où s'accroche la sangle haute du filet", "[M] N960MR (place), [P] Daher (forme)", (0, 0, -4), angle=45, **gar)
    L.append(RB.dict_ruban("CABINE_PAROIS_JONCS", "FUSELAGE", joncs(JO), "passepoil_clair", "Joncs crème des joints autour de la porte et de l'issue", "[M] N960MR, [P] Daher", ouvert=1, niv=2)); L.append(RB.dict_ruban("CABINE_PAROIS_COUTURES", "FUSELAGE", coutures(CO), "couture_claire", "Surpiqûres ton sur ton le long des joints", "[E]", ouvert=1, niv=1))
    etiquettes(DE.TAILLES); return L
