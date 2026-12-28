# -*- coding: utf-8 -*-
"""Coin avant bas des deux glaces laterales : arrondi large face / ebrasement et fente de desembuage DANS l'ebrasement, dans sa petite plaque moulee
(DEMANDE_FENTE.md du 26/12, 22 h 50 ; vrais 960 : refs/03 et refs/04). Pouces H ; longueurs en mm.
  recul(x, cote), bords(x, cote) : ouverture un peu plus grande et depart plus doux dans l'arrondi du coin ; nuls ailleurs
  contour_droite()               : ouverture de la glace droite (vitre_droite + recul)
  perce(nom, cote, m, l, x)      : la nappe ordinaire (12 rangs) dont un bloc de cases est remplace par la plaque et sa fente -> (cases retirees, V, N, U, F, poche)
  ebrasement_droite()            : nappe droite complete"""
import math
import numpy as np
import peau as K
from peau import Courbe, Maille

IN = 25.4
CENTRE = {1: 47.0, -1: 1972.0}                                                        # abscisse (mm) du milieu de l'arrondi sur vitre_porte / vitre_droite
CENTRE_F = {1: -1.0, -1: 2076.0}                                                      # milieu de la fente : 32 mm plus bas que l'arrondi (audit du 28/12, point 4 : releve sur la photo du vrai 960)
RECUL, BORD, BORD_M = 13.0, 34.0, 15.0                                                              # au milieu du coin : l'arete recule de RECUL dans la face, et le depart passe de 9 a BORD
B_F, LARG, LONG = 27.0, 3.6, 75.0                                                     # fente : distance de l'axe au joint, largeur entre flancs, longueur hors tout
H_P, B0, B1, M_A, R_P, L_P = 0.6, 3.5, 37.0, 4.0, 12.5, 1.6                             # plaque : relief, bords cote joint et cote face, marge aux bouts, rayon des coins, largeur du raccord
H_L, L_EXT, L_INT = .7, 1.2, 1.8                                                     # levre : hauteur de l'arrondi, sa largeur cote face (levre ronde) et cote glace (pente douce)
COTES = {1: dict(B_F=27.0, LARG=4.8, LONG=76.0, M_A=4.0, H_P=.6, B0=3.5, B1=34.9, R_P=12.5, H_L=.7, L_EXT=1.2, L_INT=1.8, P_CL=2.4),          # pilote : F-HAHF (bord exterieur de plaque a 5,5 mm de la fente)
         -1: dict(B_F=18.3, LARG=13.0, LONG=84.0, M_A=13.0, H_P=1.7, B0=1.9, B1=34.7, R_P=20.0, H_L=2.3, L_EXT=1.8, L_INT=3.4, P_CL=3.6)}          # copilote : N1253C, images 05 et 23 : fente large, centree dans une plaque relevee appuyee contre le joint de la glace
def _cote(c): globals().update(COTES[c])          # la plaque et la fente ne sont pas les memes des deux cotes


P_CL, P_F = 2.4, 10.0                                                                 # profondeur ou la garniture laisse place au noir ; fond
HAUT, NOIR = "z_sable", "noir_mat"
REBORD = {1: 1742.0 - 1827.61, -1: -1e9}                                               # la nappe est lissee au-dela de cette abscisse ; en deca, le rebord a deux plis (pieces6_prise.X_REB)
_M = {}


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)
def _u(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-15)


def cloche(x, cote):
    L = K.C("vitre_porte" if cote > 0 else "vitre_droite").longueur_mm; d = (np.asarray(x, float) - CENTRE[cote] + L / 2) % L - L / 2; a, b = ((-125, -45), (0, 240)) if cote > 0 else ((-240, 0), (45, 125)); return _s(d, *a) * (1 - _s(d, *b))          # cote montant, la pente file jusqu'au pied de la prise de main : plus de bec au bout de l'arrondi


def oblique(x, cote):
    """1 le long du montant oblique (coin avant bas compris), 0 ailleurs"""
    L = K.C("vitre_porte" if cote > 0 else "vitre_droite").longueur_mm; d = (np.asarray(x, float) - CENTRE[cote] + L / 2) % L - L / 2; d = d * cote; return _s(d, -125, -45) * (1 - _s(d, 480, 640))


def recul(x, cote): return RECUL * cloche(x, cote)
def bords(x, cote): b = 9.0 + (BORD_M - 9.0) * oblique(x, cote); return b + (BORD - b) * cloche(x, cote)


PLI_DR = 12.0                                                                        # le montant fixe de droite n'a que 35 mm entre la glace et le joint du pare-brise : pli recule de 12 mm seulement (28 a 39 a gauche)


def contour_droite():
    if "cd" not in _M: c = K.C("vitre_droite"); l = c.l[:len(c.q)]; g = recul(l, -1) + PLI_DR * _s(l, 1420, 1510) * (1 - _s(l, 1840, 1940)); q = c.q.copy(); k = np.flatnonzero(g > 1e-6); q[k] += c.normale(l[k], 4.0) * (g[k] / IN)[:, None]; q = np.roll(q, -int(np.argmin(abs(l - 700.0))), 0); r = _M["cd"] = Courbe(q, True, "vitre_droite6"); K._MEMO["vitre_droite6"] = r; K._MEMO["verre_vitre_droite6"] = K.verre("vitre_droite")
    return _M["cd"]


# ------------------------------------------------------------------ surface continue
def _spline(x, Y):
    """spline cubique passant par les stations (bouts libres) ; rend la fonction"""
    n = len(x); h = np.diff(x); A = np.zeros((n, n)); B = np.zeros((n,) + Y.shape[1:]); A[0, 0] = A[-1, -1] = 1; e = (slice(None),) + (None,) * (Y.ndim - 1)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; B[i] = 6 * ((Y[i + 1] - Y[i]) / h[i] - (Y[i] - Y[i - 1]) / h[i - 1])
    D = np.linalg.solve(A, B.reshape(n, -1)).reshape(B.shape)
    def f(z):
        z = np.asarray(z, float); i = np.clip(np.searchsorted(x, z) - 1, 0, n - 2); hi, p, q = h[i][e], (x[i + 1] - z)[e], (z - x[i])[e]; return D[i] * p ** 3 / 6 / hi + D[i + 1] * q ** 3 / 6 / hi + (Y[i] / hi - D[i] * hi / 6) * p + (Y[i + 1] / hi - D[i + 1] * hi / 6) * q
    return f


class Nappe:
    """le Hermite de K.ebrasement rendu continu le long du contour, sur les colonnes i0..i1 de la nappe G (12, n, 3)"""
    def __init__(s, G, l, bord, i0, i1, ex=1.25, sens=None):
        t = np.linspace(0, 1, 12) ** ex; j = [1, 4, 8]; u = t[j]; P0, P1 = G[0, i0:i1], G[-1, i0:i1]; h = lambda u: (u * (1 - u) ** 2, u * u * (u - 1)); A = np.array([h(z) for z in u]); R = np.stack([G[k, i0:i1] - ((1 + 2 * z) * (1 - z) ** 2 * P0 + z * z * (3 - 2 * z) * P1) for k, z in zip(j, u)]); T = np.linalg.lstsq(A, R.reshape(3, -1), rcond=None)[0].reshape(2, -1, 3)
        s.e = max(np.abs(G[k, i0:i1] - s.H(P0, P1, T[0], T[1], np.full(i1 - i0, t[k]))).max() * IN for k in range(12)); s.f = _spline(l[i0:i1], np.stack([P0, P1, T[0], T[1]], 1)); s.l = l[i0:i1]; s.sg = 1.0
    @staticmethod
    def H(P0, P1, T0, T1, u): u = np.asarray(u, float)[:, None]; return (1 + 2 * u) * (1 - u) ** 2 * P0 + u * (1 - u) ** 2 * T0 + u * u * (3 - 2 * u) * P1 + u * u * (u - 1) * T1
    def p(s, l, u): Z = s.f(l); return s.H(Z[:, 0], Z[:, 1], Z[:, 2], Z[:, 3], u)
    def n(s, l, u): a, b = np.clip(u - .003, 0, 1), np.clip(u + .003, 0, 1); return s.sg * _u(np.cross(s.p(l, b) - s.p(l, a), s.p(l + .2, u) - s.p(l - .2, u)))
    def carte(s, lc):
        """tables : distance au joint b(l, u) et abscisse a(l) sur l'axe de la fente"""
        s.L = np.arange(s.l[1], s.l[-2], .5); s.U = np.linspace(0, 1, 241); P = np.stack([s.p(s.L, np.full(len(s.L), u)) for u in s.U]); d = np.r_[np.zeros((1, len(s.L))), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN; s.B = d[-1] - d; u = s.u(s.L, np.full(len(s.L), B_F)); Q = s.p(s.L, u); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))] * IN; s.A = a - np.interp(lc, s.L, a)
    def u(s, l, b): f = np.clip((l - s.L[0]) / .5, 0, len(s.L) - 1.001); i = f.astype(int); f = f - i; T = s.B[:, i] * (1 - f) + s.B[:, i + 1] * f; return np.array([np.interp(x, T[::-1, k], s.U[::-1]) for k, x in enumerate(b)])
    def lu(s, ab): l = np.interp(ab[:, 0], s.A, s.L); return l, s.u(l, ab[:, 1])
    def ab(s, l, u): f = np.clip((l - s.L[0]) / .5, 0, len(s.L) - 1.001); i = f.astype(int); f = f - i; return np.stack([np.interp(l, s.L, s.A), np.array([np.interp(x, s.U, s.B[:, a] * (1 - g) + s.B[:, a + 1] * g) for x, a, g in zip(u, i, f)])], 1)
    def pose(s, ab, h=0.0): l, u = s.lu(ab); N = s.n(l, u); return s.p(l, u) + N * (np.broadcast_to(h, len(ab)) / IN)[:, None], N
    def dir(s, ab, d): return _u(s.pose(ab + .3 * d)[0] - s.pose(ab - .3 * d)[0])


def _stade(r, n=22):
    """contour a bouts ronds de rayon r (scalaire ou un rayon par point) et sa direction vers le dehors ; sens direct"""
    c = LONG / 2 - LARG / 2; m = max(2, int(round(2 * c / 3.0))); t = np.linspace(-math.pi / 2, math.pi / 2, n + 1); x = np.linspace(-c, c, m + 1)[1:-1]; D = np.r_[np.stack([np.cos(t), np.sin(t)], 1), np.tile([0., 1.], (m - 1, 1)), np.stack([-np.cos(t), -np.sin(t)], 1), np.tile([0., -1.], (m - 1, 1))]; C = np.r_[np.tile([c, 0.], (n + 1, 1)), np.stack([x[::-1], 0 * x], 1), np.tile([-c, 0.], (n + 1, 1)), np.stack([x, 0 * x], 1)]; return C + D * np.broadcast_to(np.asarray(r, float), len(D))[:, None] + [0, B_F], D


def _rect(d, n=9):
    """contour de la plaque elargi de d ; grands coins cote face, petits cote joint ; sens direct"""
    a = LONG / 2 + M_A; q = 3.0; P, D = [], []
    for cx, cy, r, w0 in ((a - R_P, B1 - R_P, R_P, 0), (-a + R_P, B1 - R_P, R_P, 90), (-a + q, B0 + q, q, 180), (a - q, B0 + q, q, 270)):
        for w in np.radians(np.linspace(w0, w0 + 90, n + 1)): D.append((math.cos(w), math.sin(w))); P.append((cx + (r + d) * D[-1][0], cy + (r + d) * D[-1][1]))
    P, D = np.array(P), np.array(D); X, Y = [], []
    for i in range(len(P)): e = P[(i + 1) % len(P)] - P[i]; k = 1 if (i + 1) % (n + 1) else int(round((2 * a if abs(e[0]) > abs(e[1]) else B1 - B0) / 3.2)); X += [P[i] + e * j / k for j in range(k)]; Y += [D[i]] * k
    return np.array(X), np.array(Y)


def _effile(x, cote):
    """demi-largeur le long de la fente : la meme partout [mesuree en 8 points sur p14 et N964BL, retours_copie8/rebord : 6,3 a 7,5 px, sans pente ; « il ne s'amincit pas », retour du 28/12]"""
    return np.full(len(x), LARG / 2)


def perce(cote, m, l, x):
    """m : nappe ordinaire (12 rangs, n + 1 colonnes) ; l : ses stations ; x : leur abscisse sur la courbe commune. Rend les cases remplacees (rangs, colonnes), les points neufs, les faces (numeros : -1 - k pour les points de m), la poche"""
    _cote(cote); L0 = K.C("vitre_porte" if cote > 0 else "vitre_droite").longueur_mm; x = CENTRE_F[cote] + (x - CENTRE_F[cote] + L0 / 2) % L0 - L0 / 2; n = len(l); G, NG = m.V.reshape(12, n + 1, 3), m.N.reshape(12, n + 1, 3); ic = int(np.argmin(abs(x - CENTRE_F[cote]))); dl = LONG / 2 + M_A + L_P + 1.2; a0, a1 = max(ic - 30, 0), min(ic + 31, n); a0 = max(a0, int(np.flatnonzero(x[:ic] < REBORD[cote])[-1]) + 1 if (x[a0:ic] < REBORD[cote]).any() else a0); lc = float(np.interp(CENTRE_F[cote], x[a0 + 1:a1 - 1], l[a0 + 1:a1 - 1])); S = Nappe(G, l, None, a0, a1); assert S.e < .02, "nappe : ecart %.3f mm" % S.e
    t = np.linspace(0, 1, 12) ** 1.25; S.sg = 1.0 if (S.n(l[[ic]], np.array([.5]))[0] @ NG[6, ic]) > 0 else -1.0; S.carte(lc); A = np.interp(l, S.L, S.A, left=-999, right=999); ia, ib = np.flatnonzero(A < -dl)[-1], np.flatnonzero(A > dl)[0]; assert A[ia] > -900 and A[ib] < 900, "fente : le bloc sort de la nappe : %s" % A[a0:a0 + 4]
    J = [j for j in range(12) if S.u(l[[ia, ic, ib]], np.full(3, B1 + L_P + 1.5)).min() > t[j]][-1]; co = [(J, i) for i in range(ia, ib + 1)] + [(j, ib) for j in range(J + 1, 12)] + [(11, i) for i in range(ib - 1, ia - 1, -1)] + [(j, ia) for j in range(10, J, -1)]
    bl = S.ab(np.array([l[i] for _, i in co]), np.array([t[j] for j, _ in co])); aire = lambda q: (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum(); co, bl = (co, bl) if aire(bl) > 0 else (co[::-1], bl[::-1]); num0 = [-1 - (j * (n + 1) + i) for j, i in co]
    V, N, U, F, T = [], [], [], [], []; tot = 0
    Ul = m.UV.reshape(12, n + 1, 2)[-1, :, 1]
    def pose(ab, h, nr=None):
        nonlocal tot
        P, M = S.pose(ab, h); lz, _ = S.lu(ab); V.append(P); N.append(M if nr is None else nr(M)); U.append(np.stack([lz, np.interp(lz, l, Ul[:n]) - ab[:, 1]], 1)); tot += len(ab); return np.arange(tot - len(ab), tot)
    def bague(I, J_): k = len(I); F.extend([[int(I[q]), int(I[(q + 1) % k]), int(J_[(q + 1) % k]), int(J_[q])] for q in range(k)])
    def plein(boucles, nums, maille, h):
        X, Fr = K.remplit([b / IN for b in boucles], maille); X = X * IN; nb = sum(map(len, boucles)); ne = pose(X[nb:], h) if len(X) > nb else np.zeros(0, int); q = np.r_[np.concatenate(nums), ne].astype(int); F.extend([[int(q[k]) if k >= 0 else None for k in f] for f in Fr])
    Bo = [_rect(L_P * k / 4) for k in range(4, -1, -1)]; ran = []          # plaque : du raccord a la nappe vers son dessus
    for k, (ab, D) in zip(range(4, -1, -1), Bo): z = k / 4; h = H_P * .5 * (1 + math.cos(math.pi * z)); p = H_P * .5 * math.pi / L_P * math.sin(math.pi * z); d3 = S.dir(ab, D); ran.append(pose(ab, h, lambda M: _u(M + d3 * p)))
    plein([bl, Bo[0][0]], [num0, ran[0]], (6.0, 6.0), 0.0)
    for a, b in zip(ran[:-1], ran[1:]): bague(a, b)
    C0, D = _stade(0.0); lam = L_EXT + (L_INT - L_EXT) * _s(-D[:, 1], -.1, .95); r0 = _effile(C0[:, 0], cote); lev = []
    for w in np.linspace(0, math.pi / 2, 7): ab, _ = _stade(r0 + lam * (1 - math.sin(w))); d3 = S.dir(ab, D); lev.append((ab, pose(ab, H_P - H_L * (1 - math.cos(w)), lambda M: _u(M * (lam * math.cos(w))[:, None] - d3 * H_L * math.sin(w)))))
    plein([Bo[-1][0], lev[0][0]], [ran[-1], lev[0][1]], (5.0, 5.0), H_P)
    for a, b in zip(lev[:-1], lev[1:]): bague(a[1], b[1])
    ab, _ = _stade(r0 * .94); d3 = S.dir(ab, D); fl = lambda M: _u(M * .08 - d3); bague(lev[-1][1], pose(ab, H_P - P_CL, fl)); nF = len(F)
    a = pose(ab, H_P - P_CL, fl); ab2, _ = _stade(r0 * .7); b = pose(ab2, H_P - P_F, fl); bague(a, b); c = pose(ab2, H_P - P_F); plein([ab2], [c], (6.0, 6.0), H_P - P_F)
    V, N, U = np.concatenate(V), np.concatenate(N), np.concatenate(U); _M[cote] = dict(S=S, lc=lc, bloc=(J, ia, ib)); return (J, ia, ib), V, N, U, F, nF


def assemble(m, n, extra, garde_case=None):
    """remplace dans m (Maille dont les 12 (n + 1) premiers points sont la nappe ordinaire) les cases du bloc par la plaque ; rend la maille, fente comprise"""
    (J, ia, ib), V, N, U, F, nF = extra; st = lambda j, i: j * (n + 1) + i; q0 = {frozenset((st(j, i), st(j, i + 1), st(j + 1, i + 1), st(j + 1, i))) for j in range(J, 11) for i in range(ia, ib)}; g = np.array([frozenset(int(k) for k in f if k >= 0) not in q0 for f in m.F]); assert (~g).sum() == len(q0), "bloc : %d cases sur %d" % ((~g).sum(), len(q0))
    k0 = len(m.V); G = np.array([[(-1 if k is None else k + k0 if k >= 0 else -1 - k) for k in f] for f in F]); T = np.array([HAUT] * nF + [NOIR] * (len(F) - nF), object); VV, NN = np.r_[m.V, V], np.r_[m.N, N]; f = VV[G[:, :3]]; s = (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) * NN[G[:, :3]].sum(1)).sum(1) < 0; q = G[:, 3] >= 0; G[s & q] = G[s & q][:, [0, 3, 2, 1]]; G[s & ~q, :3] = G[s & ~q][:, [0, 2, 1]]
    r = Maille(VV, NN, np.r_[m.F[g], G], np.r_[m.UV, U], np.r_[np.where(np.isin(m.T[g].astype(str), (NOIR, "anodise_gris")), m.T[g], HAUT).astype(object), T]); return r._extrait(np.ones(len(r.F), bool))


def ebrasement_droite():
    c = contour_droite(); l = c.stations(24); x = K.C("vitre_droite").proche(c.a(l))[0]; m = K.ebrasement("vitre_droite6", 12.0, bord_mm=bords(x, -1), rangs=11, pas_mm=24, tendre=False); return K.detend(assemble(m, len(l), perce(-1, m, l, x)))


def mesures():
    """rayons de courbure le long de la coupe au milieu du coin, distance de la fente au joint"""
    r = {}
    for c, d in _M.items():
        if c not in (1, -1): continue
        S = d["S"]; R = []
        for l in (d["lc"] - 30, d["lc"], d["lc"] + 30): P = S.p(np.full(400, l), np.linspace(0, 1, 400)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] * IN; T = np.gradient(P * IN, s, axis=0); R.append(round(float(1 / np.linalg.norm(np.gradient(T, s, axis=0), axis=1)[4:-4].max()), 1))
        r[c] = dict(rayon_min_mm=R, bloc=d["bloc"], largeur=round(float(S.B[0].max()), 1))
    return r
