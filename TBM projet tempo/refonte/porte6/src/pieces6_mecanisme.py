# -*- coding: utf-8 -*-
"""Module `mecanisme` : tout ce que l'on voit porte pilote OUVERTE (tranche, joint, cadre, seuil, penes et gaches, retenue). Meme interface que les pieces_fus_* : pieces(), DECORS, LIGNES, FEUX.
Dessine dans l'etat FERME, repere H = (x, y, a) en pouces ; cotes en MILLIMETRES dans les sections. Bords : courbes communes de peau.py.
  l       : abscisse (mm) le long de K.C("porte_pilote") : 0 haut du montant avant, 180 a 500 pan oblique, 700 a 850 haut, 1000 a 1350 arriere, 1350 a 1700 pan arriere, 1800 a 2050 pan du bas, 2100 a 2330 seuil, 2400 a 2850 avant
  IN(l, t, h) : point a t mm de la courbe (+ dehors), h mm derriere S (vers la tole)       EX(l, e, d) : point a e mm du trou de la tole (+ dehors), d mm sous la peau exterieure
  nappe (L, U) : bande reglee entre deux lignes, U en mm depuis le bord cabine
Pieces remplacees, noms gardes : PP_CAISSON PP_JOINT_TUBE PP_FERRURES_PORTE PP_PENE_AR/_HAUT/_AV/_BAS PP_CADRE PP_CADRE_JOINT PP_HABILLAGE_CLAIR PP_HABILLAGE_GRIS PP_SEUIL PP_GACHES PP_FERRURES_CADRE PP_BAGUE_PICOTS PP_CORDON PP_CORDON_BAS. Neuves : PP_TRANCHE_CLAIRE PP_TRANCHE_SOMBRE PP_CADRE_VIS PP_FOND_JOINT.
Mouvement : groupes, axes, angles et durees de mouv_fus_porte_pilote.py ; seuls les quatre PIVOTS des penes suivent la nouvelle tranche (PENES6 ; applique_mouvement() les pose dans MV.PENES et MV.GROUPES)."""
import os, sys, math
import numpy as np
_ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); _T = _ICI.split("/refonte/")[0] + "/"
for _p in (_T + "refonte/avion/src/fuselage", _T + "refonte/porte6/src"):
    if _p not in sys.path: sys.path.insert(0, _p)
import peau as K
from geo import *
import formes as X
import cotes_fuselage as F
import mouv_fus_porte_pilote as MV
import trous_fus_porte_pilote as TR

MM = 25.4; PP, FU = "PORTE_PILOTE", "FUSELAGE"; DECORS, LIGNES, FEUX = [], [], []
FIN_HAUT = "z_sable"; FIN_BAS = dict(claire="z_cuir_paroi", sombre="z_moule_ebene")[os.environ.get("TBM_PAROI_BASSE", "claire")]          # haut LIGHT SAND, bas BEIGE GRAY (tranche au cahier le 26/12) : la teinte exacte se regle dans finitions.py
NOIR, JOINT, DORE, FOND_FIN = "peinture_noire", "fonte_grise", "cadmium_jaune", "joint_noir"
_n = lambda v: np.asarray(v, float) / np.linalg.norm(v)
_u = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def lisse_(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ================================================================== lignes de base
C_, V_ = K.C("porte_pilote"), K.verre("porte_pilote"); TOUR = C_.longueur_mm


def _table():
    l = np.arange(0, int(TOUR)) * TOUR / int(TOUR); Lv = V_.longueur_mm; k = np.unwrap(V_.proche(C_.a(l))[0] * 2 * np.pi / Lv) * Lv / 2 / np.pi; r = k - l * Lv / TOUR; g = np.exp(-np.linspace(-3, 3, 91) ** 2 / 2); g /= g.sum(); r = np.convolve(np.r_[r[-45:], r, r[:45]], g, "valid"); y = K.exterieur(V_.a(r + l * Lv / TOUR))[:, 1]; return l, r, y


_L, _R, _Y = _table()
def lv(l): return np.interp(np.asarray(l, float) % TOUR, _L, _R, period=TOUR) + np.asarray(l, float) * V_.longueur_mm / TOUR
def IN_(l, t, h): l = np.atleast_1d(np.asarray(l, float)); t, h = (np.broadcast_to(np.asarray(v, float), l.shape) for v in (t, h)); return K.point(C_.a(l) + C_.normale(l) * (t / MM)[:, None], -h)
def EX(l, e, d): l = np.atleast_1d(np.asarray(l, float)); k = lv(l); e, d = (np.broadcast_to(np.asarray(v, float), l.shape) for v in (e, d)); return K.exterieur(V_.a(k) + V_.normale(k) * (e / MM)[:, None], d)
def l_y(y, a, b):
    """abscisse, entre a et b, ou le trou de la tole est a la hauteur y"""
    l = np.arange(a, b, .5); return float(l[np.abs(np.interp(l % TOUR, _L, _Y, period=TOUR) - y).argmin()])


def charn(n):
    """repere d'une charniere (comme dans pieces_fus_porte_pilote) : colonnes vers l'arriere, axe, dehors"""
    c = TR.centre(n); t = np.array(TR.AXE, float); q = -K.normale(K.vers_carte(np.array(c, float)[None], "X")[0], K._CX)[0]; q = _n(q - (q @ t) * t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(t, q), t, q, c; return M


L_CH = [float(V_.proche(K.vers_carte(((charn(n) @ [p, 0, .6, 1])[:3])[None], "X")[0])[0][0]) for n, p in (("HAUTE", 1.55), ("BASSE", 1.44))]
_ld = np.arange(2300., 2900., .5); L_CH = [float(_ld[np.abs((lv(_ld) - k + V_.longueur_mm / 2) % V_.longueur_mm - V_.longueur_mm / 2).argmin()]) for k in L_CH]          # abscisses des deux bras
PLONGE = 28.4                                                                         # derriere les charnieres le joint passe 28 mm plus profond [M] n330kt_ml_pil
def plonge(l): l = np.asarray(l, float) % TOUR; return lisse_(l, L_CH[1] - 118, L_CH[1] - 44) * (1 - lisse_(l, L_CH[0] + 44, L_CH[0] + 118))
def D0(l): return 2.2 + PLONGE * plonge(l)                                            # dessus du joint du cadre, sous la peau

L_AR, L_AV = 1356.0, 2775.0                                                           # la ceinture coupe la porte ici : clair au-dessus, sombre au-dessous
NICHE = (2129.0, 2149.0, 2594.0, 2613.0)                                              # le marchepied replie : la tranche y commence 34 mm derriere S
def h0(l): l = np.asarray(l, float) % TOUR; return 8.0 + 28.2 * lisse_(l, *NICHE[:2]) * (1 - lisse_(l, *NICHE[2:]))


# ---- tranche de porte : de A (sous la retombee de la garniture) a B (au ras du joint)
E_B = -20.6
def _dA(l): return IN_(l, -2.9 - .7 * (np.asarray(h0(l)) - 8) / 28, h0(l))
def _dB(l): return EX(l, E_B, D0(l) + 18.6)
# ---- cadre : clair de A a M, puis bande noire en retrait de M' a E
def _dehors(l): return _u(IN_(l, 6, 20) - IN_(l, 0, 20))
def _cA(l): return IN_(l, 3.4, 8)
def _cE(l): return EX(l, 4.0, D0(l) + 15.0)
def PART(l): l = np.asarray(l, float) % TOUR; return (.52 + .36 * lisse_(l, 1645, 1695) * (1 - lisse_(l, 1780, 1828)))[:, None]          # part de l'habillage dans la largeur du cadre ; plus large autour de la bague d'air
def _cM(l): return _cA(l) * (1 - PART(l)) + _cE(l) * PART(l) + _dehors(l) * (.8 / MM)
def _cN(l): return _cA(l) * (1 - PART(l)) + _cE(l) * PART(l) + _dehors(l) * (5.0 / MM)


class Nappe:
    """bande reglee entre les lignes A(l) et B(l) ; sens : +1 si la face vue regarde le dehors du contour (porte), -1 vers la baie (cadre)"""
    def __init__(s, A, B, sens): s.A, s.B, s.sens = A, B, sens; s._l = np.arange(-60, TOUR + 700, 2.0); s._w = np.linalg.norm(B(s._l) - A(s._l), axis=1) * MM
    def w(s, l): return np.interp(l, s._l, s._w)
    def p(s, l, u): l, u = (np.atleast_1d(np.asarray(v, float)) for v in np.broadcast_arrays(l, u)); a, b = s.A(l), s.B(l); return a + (b - a) * (u / s.w(l))[:, None]
    def n(s, l, u):
        l, u = (np.atleast_1d(np.asarray(v, float)) for v in np.broadcast_arrays(l, u)); f = u / s.w(l); g = lambda x: s.p(x, f * s.w(x)); n = _u(np.cross(g(l + 1.5) - g(l - 1.5), s.B(l) - s.A(l))); d = _dehors(l) * s.sens; return n * np.where((n * d).sum(1) < 0, -1, 1)[:, None]
    def M(s, l, u, z=0.0): Z = s.n(l, u)[0]; y = _u(s.B(np.array([l])) - s.A(np.array([l])))[0]; y = _n(y - (y @ Z) * Z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, Z), y, Z, s.p(l, u)[0] + Z * z / MM; return M          # Y vers la tole, Z vers l'oeil
    def pied(s, P, l0, l1):
        """(l, u) du point de la nappe le plus proche de P"""
        l = np.arange(l0, l1, 1.0); a, b = s.A(l), s.B(l); d = b - a; f = np.clip(((P - a) * d).sum(1) / (d * d).sum(1), 0, 1); i = np.linalg.norm(a + d * f[:, None] - P, axis=1).argmin(); return float(l[i]), float(f[i] * s.w(l[i]))


TR_, CL, BN = Nappe(_dA, _dB, 1), Nappe(_cA, _cM, -1), Nappe(_cN, _cE, -1)


def _serre(P, l_st, du=9.0):
    """points d'un contour (L, U) : ajoute les stations l_st sur les longs cotes et un point tous les du mm en travers"""
    R = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        R.append(a); d = b - a
        if abs(d[0]) > 6: x = l_st[(l_st > min(a[0], b[0]) + 2.5) & (l_st < max(a[0], b[0]) - 2.5)]; x = x if d[0] > 0 else x[::-1]; R += [a + d * ((v - a[0]) / d[0]) for v in x]
        elif abs(d[1]) > 1.6 * du: n = int(math.ceil(abs(d[1]) / du)); R += [a + d * i / n for i in range(1, n)]
    return np.array(R)


def _offset(P, d):
    """contour ferme (sens direct) recule de d vers l'interieur"""
    e = _u(np.roll(P, -1, 0) - P); n = np.stack([-e[:, 1], e[:, 0]], 1); m = n + np.roll(n, 1, 0); m /= np.maximum((m * n).sum(1), .5)[:, None]; return P + m * d, -_u(m)


def etale(N_, ext, trous=(), r=2.5, prof=6.0, r_t=1.2, prof_t=3.4, maille=(26.0, 13.0), fin="", chant=None, narc=3):
    """maille d'une nappe : contour ext (L, U) en mm et trous, bords roules de rayon r et repliés de prof mm derriere ; normales exactes ; UV en mm"""
    D, bords = [], []
    for k, c in enumerate([ext] + list(trous)):
        c = np.asarray(c, float); c = c if aire(c) > 0 else c[::-1]; R, H = (r, prof) if k == 0 else (r_t, prof_t); s = 1 if k == 0 else -1; q, nu = _offset(c, s * R); nu = nu * s; V, N, U, F_, T = [], [], [], [], []; m = len(c); rg = [(R - R * math.sin(w), -(R - R * math.cos(w)), math.sin(w), R * w) for w in np.linspace(0, math.pi / 2, narc + 1)]
        rg += [(0, -R, 1, R * math.pi / 2), (0, -H, 1, R * math.pi / 2 + H - R)]; nr = len(rg)
        for t, e, sn, ar in rg:
            Q = c + (q - c) * (t / R); P, M = N_.p(Q[:, 0], Q[:, 1]), N_.n(Q[:, 0], Q[:, 1]); W = _u(N_.p(Q[:, 0] + nu[:, 0], Q[:, 1] + nu[:, 1]) - N_.p(Q[:, 0] - nu[:, 0], Q[:, 1] - nu[:, 1])); W = _u(W - (W * M).sum(1)[:, None] * M); V.append(P + M * (e / MM)); N.append(M * math.sqrt(max(0, 1 - sn * sn)) + W * sn); U.append(q + nu * ar)
        j = np.arange(m); z = (j + 1) % m
        for i in list(range(nr - 3)) + [nr - 3 + 1]:
            a, b = i * m, (i + 1) * m; f = np.stack([a + j, b + j, b + z, a + z], 1); F_.append(f if s > 0 else f[:, ::-1]); T += ["%s" % (chant or fin) if i >= nr - 2 else fin] * m
        D.append((np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(F_), T)); bords.append(q)
    X_, G = K.remplit([b / MM for b in bords], maille); X_ = X_ * MM; nb = [len(b) for b in bords]; ni = sum(nb); P, N = N_.p(X_[ni:, 0], X_[ni:, 1]), N_.n(X_[ni:, 0], X_[ni:, 1]); V, M, U, Fa, T, dec = [P], [N], [X_[ni:]], [], [], [len(P)]
    for d in D: V.append(d[0]); M.append(d[1]); U.append(d[2]); Fa.append(d[3] + dec[-1]); T += d[4]; dec.append(dec[-1] + len(d[0]))
    co = np.concatenate([dec[i] + np.arange(nb[i]) for i in range(len(D))] + [np.arange(len(P))]); G = np.where(G >= 0, co[G], -1); m = K.Maille(np.concatenate(V), np.concatenate(M), np.r_[G, np.concatenate(Fa)], np.concatenate(U), [fin] * len(G) + T)
    f = m.F[:, :3]; g = (np.cross(m.V[f[:, 1]] - m.V[f[:, 0]], m.V[f[:, 2]] - m.V[f[:, 0]]) * m.N[f].sum(1)).sum(1)
    if np.median(np.sign(g)) < 0: m.F = np.where(m.F[:, 3:] >= 0, m.F[:, [0, 3, 2, 1]], np.c_[m.F[:, [0, 2, 1]], m.F[:, 3]])
    return K.detend(m, 25)


def bande(N_, l0, l1, encoches=(), u0=0.0, extra=(), pas=16.0, marge=0.0):
    """contour d'une nappe de l0 a l1 (l1 peut depasser le tour), de u0 au bord B ; encoches : [(l, demi-longueur, u bas)] ouvertes sur le bord B, ou (l, demi, -u haut) sur le bord A"""
    s = C_.stations(pas); s = np.concatenate([s + k * TOUR for k in (-1, 0, 1)]); s = np.unique(np.r_[s, extra]); s = s[(s > l0 + 5) & (s < l1 - 5)]; w = lambda x: float(N_.w(x)) - marge
    B, A = [], []
    for l, d, u in encoches:
        co = lambda q: X.adouci(q, 5.0, 22.5)
        if u > 0: q = [(l + d, w(l + d)), (l + d, u), (l - d, u), (l - d, w(l - d))]; B.append((l - d, l + d, [q[0]] + _coin(q[0], q[1], q[2], 5) + _coin(q[1], q[2], q[3], 5) + [q[3]]))
        else: q = [(l - d, u0), (l - d, -u), (l + d, -u), (l + d, u0)]; A.append((l - d, l + d, [q[0]] + _coin(q[0], q[1], q[2], 5) + _coin(q[1], q[2], q[3], 5) + [q[3]]))
    P = [(l0, u0)]
    for a, b, q in sorted(A): P += [(x, u0) for x in s if P[-1][0] + 4 < x < a - 4] + q
    P += [(x, u0) for x in s if x > P[-1][0] + 4] + [(l1, u0)]; n = max(1, int(round(w(l1) - u0) / 11)); P += [(l1, u0 + (w(l1) - u0) * i / n) for i in range(1, n)] + [(l1, w(l1))]
    for a, b, q in sorted(B)[::-1]: P += [(x, w(x)) for x in s[::-1] if b + 4 < x < P[-1][0] - 4] + q
    P += [(x, w(x)) for x in s[::-1] if x < P[-1][0] - 4] + [(l0, w(l0))]; n = max(1, int(round(w(l0) - u0) / 11)); P += [(l0, w(l0) + (u0 - w(l0)) * i / n) for i in range(1, n)]
    P = np.array(P); e = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); return P[e > .05]


def _coin(a, b, c, r, n=4):
    """conge de rayon r au sommet b"""
    a, b, c = (np.array(v, float) for v in (a, b, c)); u, v = _n(a - b), _n(c - b); r = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); o = b + (u + v) * r; return [tuple(o - v * r * math.cos(t) - u * r * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 1)]


def tend(V, fin, ferme=False, boucle=False, vers=None, angle=35.0, bouts=False):
    """nappe ou solide tendu sur une grille V (k sections, m points, 3) ; vers : direction (k, 3) ou (3,) que la face vue regarde (nappe ouverte)"""
    V = np.asarray(V, float); k, m, _ = V.shape; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[V, V[:1]], axis=0), axis=2).mean(1))]; H = np.r_[0, np.cumsum(np.linalg.norm(np.roll(V, -1, 1) - V, axis=2).mean(0))]; F_, U = [], []
    for i in range(k if ferme else k - 1):
        j = (i + 1) % k; b = math.floor(L[i] / 45.0) * 500.0
        for q in range(m if boucle else m - 1): r = (q + 1) % m; F_.append((i * m + q, i * m + r, j * m + r, j * m + q)); U.append([(b + L[i], H[q]), (b + L[i], H[q + 1]), (b + L[i + 1], H[q + 1]), (b + L[i + 1], H[q])])
    if bouts and boucle and not ferme:
        for i, sg in ((0, -1), (k - 1, 1)): f = [i * m + q for q in range(m)]; f = f if sg > 0 else f[::-1]; F_.append(tuple(f)); U.append([(9000 + sg * 40 + L[1] * 0 + float((V[i][q % m] - V[i][0]) @ _n(V[i][m // 2] - V[i][0])), float(np.linalg.norm(V[i][q % m] - V[i][0]))) for q in f])
    p = Piece(); W = V.reshape(-1, 3)
    if vers is not None:
        d = np.broadcast_to(np.asarray(vers, float), (k, 3)); g = [np.cross(W[f[2]] - W[f[0]], W[f[3]] - W[f[1]]) @ d[f[0] // m] for f in F_]
        if sum(g) < 0: F_ = [f[::-1] for f in F_]; U = [u[::-1] for u in U]
    p.ajoute(W, F_, U, fin); return X.lisse(p, angle)


def puits(P, z, fin="noir_mat", fond=True):
    """creux borgne : anneau P (n, 3) prolonge du vecteur z (pouces), et son fond ; faces tournees vers le vide"""
    P = np.asarray(P, float); n = len(P); Q = P + np.asarray(z, float) if np.ndim(z) == 1 else np.asarray(z, float); V = np.r_[P, Q]; c = V.mean(0); F_ = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; a = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; h = float(np.linalg.norm(Q[0] - P[0])); U = [[(6000 + a[i], 0), (6000 + a[i + 1], 0), (6000 + a[i + 1], h), (6000 + a[i], h)] for i in range(n)]
    g = sum(np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]]) @ (c - V[list(f)].mean(0)) for f in F_)
    if g < 0: F_ = [f[::-1] for f in F_]; U = [u[::-1] for u in U]
    p = Piece().ajoute(V, F_, U, fin)
    if fond:
        f = tuple(range(n)); N_ = sum(np.cross(Q[i] - Q[0], Q[(i + 1) % n] - Q[0]) for i in range(1, n - 1)); f = f if N_ @ (P.mean(0) - Q.mean(0)) > 0 else f[::-1]; x = _n(Q[1] - Q[0]); y = np.cross(_n(N_), x); p.ajoute(Q, [f], [[(7000 + float((Q[i] - Q[0]) @ x), float((Q[i] - Q[0]) @ y)) for i in f]], fin)
    return p


# ================================================================== penes : memes groupes, memes angles, memes axes ; places sur la nouvelle tranche. (l, u depuis le bord cabine) ; formes en mm dans le repere du pene : X le long du contour, Y vers la tole, Z vers le cadre
S_PENE = {"PP_PENE_AR": (1024.0, 16.5), "PP_PENE_HAUT": (497.0, 24.5), "PP_PENE_AV": (184.0, 24.5), "PP_PENE_BAS": (1862.0, 27.0)}
G_PENE = {"PP_PENE_AR": dict(pivot=(-52, -19.0), bout=(0, 25.0)), "PP_PENE_HAUT": dict(pivot=(-54, -24.0), bout=(0, 29.0)), "PP_PENE_AV": dict(pivot=(-46, -22.0), bout=(0, 29.0)), "PP_PENE_BAS": dict(pivot=(-46, -20.0), bout=(0, 26.0))}
_yt = TR_.M(2478.0, 12.0)[:3, 1]; TIGE6 = tuple(np.round(np.array(v, float) + _yt * dy / MM + TR_.M(2478.0, 12.0)[:3, 2] * dz / MM, 4) for v, dy, dz in (((23.60, -4.03, -116.66), 4.0, -3.0), ((23.45, -4.00, -117.43), 8.0, 0.0)))          # tige basse : attaches decalees de 5 et 8 mm : elle ne coupe plus le bord de la tranche et passe a 1,7 mm de la poche de charniere, porte ouverte
PENES6 = {}


PENCHE = {"PP_PENE_HAUT": 1.0, "PP_PENE_AV": 1.0}                                      # 0 : parallele a la garniture ; 1 : a mi-chemin de la normale de la tranche
def rep_pene(k):
    """repere d'un pene : origine sur la tranche, Z vers le cadre PARALLELE a la garniture (le logement ne la perce pas), Y vers la tole, X le long du contour"""
    l, u = S_PENE[k]; M = TR_.M(l, u); z = _dehors(np.array([l]))[0]; z = _n(z + PENCHE.get(k, 0) * M[:3, 2]); y = M[:3, 1]; y = _n(y - (y @ z) * z); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(y, z), y, z; return M


for _k, (_l, _v) in S_PENE.items():
    _M = rep_pene(_k); _a = G_PENE[_k]; PENES6[_k] = dict(p=tuple(_M[:3, 3]), n=tuple(_M[:3, 2]), x=tuple(_M[:3, 0]), y=0.0, pivot=tuple(v / MM for v in _a["pivot"]), coude=(0.0, -.30), bout=tuple(v / MM for v in _a["bout"]), angle=MV.PENES[_k]["angle"], axe=.20)


def applique_mouvement(mv=MV):
    """met les quatre pivots a leur nouvelle place ; a appeler avant toute pose (ou recopier PENES6 dans mouv_fus_porte_pilote.PENES). Durees, angles, noms et parents ne changent pas."""
    for k, v in PENES6.items(): mv.PENES[k].update(v); mv.GROUPES[k]["origine"] = tuple(mv.axe_pene(mv.PENES[k])[0])
    mv.TIGE = TIGE6; mv.GROUPES["PP_CORDON_BAS"]["origine"] = tuple(TIGE6[0])


applique_mouvement()
FENTE = {"PP_PENE_AR": (52, 20, 6), "PP_PENE_HAUT": (52, 17, 8.4), "PP_PENE_AV": (52, 17, 8.4), "PP_PENE_BAS": (50, 19, 9.4)}          # longueur, largeur, coins ; la fente est decalee vers le pivot
DX = 1.0                                                                            # decalage du centre de la fente
CENTREUR, ANNEAU, FERRURE = (1500.0, 30.0), (1737.0, 42.0), (1308.0, None)            # pion conique, raccord d'air, ferrure a fourche
AN_R, AN_T = 31.0, 21.5


def _rec(M_, l, u, L, H, r, dx=0.0, n=4):
    """rectangle a coins ronds autour de (l, u), en (L, U) ; X du repere va vers les l decroissants ou croissants selon la nappe"""
    s = 1.0 if (M_.M(l, u)[:3, 0] @ (M_.p(l + 1, u)[0] - M_.p(l - 1, u)[0])) > 0 else -1.0; c = l + s * dx; q = [(c - L / 2, u - H / 2), (c + L / 2, u - H / 2), (c + L / 2, u + H / 2), (c - L / 2, u + H / 2)]; r = min(r, min(L, H) / 2 - .05); P = []
    for i in range(4): P += _coin(q[i - 1], q[i], q[(i + 1) % 4], r, n)
    P = np.array(P); d = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); P = P[d > .15]; R = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        m = max(1, int(np.linalg.norm(b - a) / 14)); R += [a + (b - a) * i / m for i in range(m)]
    return np.array(R)


def _rond(l, u, r, n=28): t = np.arange(n) * 2 * np.pi / n; return np.stack([l + r * np.cos(t), u + r * np.sin(t)], 1)


# retenue : la tige basse et le cordon traversent la tranche la ou la droite de leurs attaches la coupe
def _traverse(A, B, l0, l1):
    f = np.linspace(-.5, 1.6, 211); P = np.array(A) + (np.array(B) - np.array(A)) * f[:, None]; r = [(lambda q: (np.linalg.norm(TR_.p(*q)[0] - p), q))(TR_.pied(p, l0, l1)) for p in P[::3]]; return min(r, key=lambda v: v[0])[1]


Q_TIGE, Q_CORDON = _traverse(*MV.TIGE, 2400, 2560), TR_.pied(np.array(MV.CORDON[1]), 2560, 2700)


def trous_tranche():
    R = {}
    for k, (l, u) in S_PENE.items(): L, H, r = FENTE[k]; R[k] = _rec(TR_, l, u, L, H, r, DX)
    R["centreur"] = _rond(*CENTREUR, 15.0); R["anneau"] = _rond(*ANNEAU, AN_R - 3.0, 32); R["tige"] = _rec(TR_, Q_TIGE[0], 8.9, 16, 17.8, 4.5, .7, 3); return R


def fond_trou(N_, c, prof, dz=2.8, fin="noir_mat"):
    """habillage noir d'un trou de nappe : part 5 mm derriere la face, un peu plus large que le trou"""
    l, u = c.mean(0); M = N_.M(l, u); q = np.asarray(c) + 1.0 * _u(c - c.mean(0)); P = N_.p(q[:, 0], q[:, 1]) - N_.n(q[:, 0], q[:, 1]) * (dz / MM); h = (P - M[:3, 3]) @ M[:3, 2]; Q = P - np.outer(h + prof / MM, M[:3, 2]); return puits(P, Q, fin)


def _sous_S(P, y, h=6.5):
    """pousse vers la tole (y) les points qui seraient a moins de h mm derriere S : un logement ne perce jamais la garniture"""
    P = np.array(P, float)
    for _ in range(5): q = K.vers_carte(P, "S"); q = np.asarray(q[0] if isinstance(q, tuple) else q)[:, :2]; S = K.point(q, 0.0); N = _u(K.point(q, 10.0) - S); d = -((P - S) * N).sum(1) * MM; P = P + np.outer(np.maximum(h - d, 0) / MM / max(.5, float(-(N @ y).mean())), y)
    return P


PROF_L = 44.0                                                                          # fond des logements, derriere la tranche
def logis(N_, k):
    """logement noir d'un pene, plus grand que sa fente (le bras y tourne) : retour sombre derriere le bord, puis boite"""
    l, u = S_PENE[k]; L_, H, r = FENTE[k]; c = _rec(N_, l, u, L_, H, r, DX); px = G_PENE[k]["pivot"][0]; s = 1.0 if N_.M(l, u)[:3, 0] @ (N_.p(l + 1, u)[0] - N_.p(l - 1, u)[0]) > 0 else -1.0; x, y = (c[:, 0] - l) * s, c[:, 1] - u; x0, x1 = px - 16.0, DX + L_ / 2 + 4.0; X_ = x0 + (x - DX + L_ / 2) / L_ * (x1 - x0); Y_ = y / (H / 2) * max(H / 2 + 1.5, 13.0)
    M = rep_pene(k); pt = lambda a, b, dz: N_.p(l + s * a, u + b) - N_.n(l + s * a, u + b) * (dz / MM); A = pt(x, y, 3.0); B = pt(X_, Y_, 4.2); h = (B - M[:3, 3]) @ M[:3, 2]; hs = 12.5 if k == "PP_PENE_HAUT" else 6.5; Q = _sous_S(B - np.outer(h + PROF_L / MM, M[:3, 2]), M[:3, 1], hs); B = _sous_S(B, M[:3, 1], hs);          # pene haut : la garniture y descend de 8 a 11 mm vers la glace (prise de main), le logement passe dessous
    return tend(np.stack([A, B], 1), "noir_mat", True, vers=M[:3, 2]) + puits(B, Q, "noir_mat")


def tranche():
    """retour de garniture : une tranche plate de chaque ton, decoupes franches"""
    R = trous_tranche(); L = []; av = L_AV - TOUR
    m = etale(TR_, bande(TR_, av + .75, L_AR - .75), [np.asarray(R[k]) for k in ("PP_PENE_AR", "PP_PENE_HAUT", "PP_PENE_AV")], fin=FIN_HAUT)
    L.append(dict(p=("maille", m), nom="PP_TRANCHE_CLAIRE", os_=PP, atlas="P", densite=1.0, detail="GARNITURE", ouvert=1, eclate=(5, 0, 0), ref="[M] hahf_pilote, t980_pilote_z", libelle="Tranche de la porte, retour clair de la garniture haute : trois découpes franches pour les pênes"))
    m = etale(TR_, bande(TR_, L_AR + .75, L_AV - .75, [(Q_CORDON[0], 8.0, float(TR_.w(Q_CORDON[0])) - 13.0), (Q_TIGE[0], 8.0, -17.8)], extra=np.r_[np.linspace(NICHE[0], NICHE[1], 5), np.linspace(NICHE[2], NICHE[3], 5)]), [np.asarray(R[k]) for k in ("PP_PENE_BAS", "centreur", "anneau")], fin=FIN_BAS)
    L.append(dict(p=("maille", m), nom="PP_TRANCHE_SOMBRE", os_=PP, atlas="P", densite=1.0, detail="GARNITURE", ouvert=1, eclate=(5, 0, 0), ref="[M] hahf_pilote, t980_pilote_z", libelle="Tranche de la porte, retour de la garniture basse : pêne du bas, pion conique, raccord d'air, passages de la tige et du cordon de retenue"))
    return L


# ================================================================== joint de porte et caisson noir
def _st(pas=18.0, plus=()):
    """stations du tour : arrondis suivis, plongees du joint serrees"""
    s = C_.stations(pas); b = [np.arange(a, c, 4.5) for a, c in ((L_CH[1] - 122, L_CH[1] - 40), (L_CH[0] + 40, L_CH[0] + 122))]; s = np.sort(np.r_[s[[not any(x[0] - 5 < v < x[-1] + 5 for x in b) for v in s]], np.concatenate(b)] % TOUR)
    if len(plus): plus = np.sort(np.asarray(plus) % TOUR); s = np.sort(np.r_[s[[np.abs(v - plus).min() > 4 for v in s]], plus])
    return s


R_TUBE, E_TUBE = 7.9, -10.0
def joint_caisson():
    l = _st(16.0); d = D0(l); a = np.r_[np.linspace(-125, 85, 9), 150] * RAD; et = E_TUBE - 2.2 * lisse_(l, 2240, 2350) * (1 - lisse_(l, 2430, 2530)); V = np.stack([EX(l, et + R_TUBE * math.cos(v), d + 6.6 + R_TUBE * math.sin(v)) for v in a], 1)          # il affleure la peau et finit a 14,5 mm dessous
    L = [dict(p=tend(V, JOINT, True, True, angle=80), nom="PP_JOINT_TUBE", os_=PP, atlas="P", densite=1.0, eclate=(8, 0, 0), ref="[M] hahf_pilote, n330kt_ml_pil", libelle="Gros joint tubulaire gris clair, continu sur tout le tour de la porte ; il plonge derrière les charnières")]
    l = _st(16.0); d = D0(l); V = np.stack([EX(l, e, x) for e, x in ((-3.2, 1.95), (-18.0, 1.6), (-18.0, d + 9.0), (-18.6, d + 18.4), (-20.5, d + 20.6), (-31.0, d + 21.2))], 1); q = Piece()
    L.append(dict(p=garde_sens(tend(V, NOIR, True, False, vers=_dehors(l), angle=50)), nom="PP_CAISSON", os_=PP, atlas="P", densite=.7, ouvert=1, eclate=(11, 0, 0), ref="[M] hahf_pilote", libelle="Caisson noir de la porte : il porte le joint ; entre lui et la tranche, un trait noir de 4 mm")); return L


# ================================================================== fond noir du jeu : tout est porte par la porte et part avec elle vers le dehors
FOND = (-2.7, 1.0, 1.7, 1.1)                                                          # levre : t du pied, t du bord (elle double de 2 mm la levre fixe, qui finit a t -1,15), avance sur h0, epaisseur
L_LANGUETTE = (2100.0, 2425.0)                           # au droit du marchepied, ou la levre fixe s'interrompt
NICHE_F = (2143.0, 2151.0, 2607.0, 2615.0)                                            # flancs du renfoncement de la garniture, releves sur pieces6_porte.blend
def fond_noir():
    """levre noire continue derriere la levre fixe de l'entourage (dessous a 5 mm), 1,3 mm plus loin ; dans le renfoncement du marchepied elle suit la tranche, 34 mm derriere S. En bas, languette sous la tole, derriere les levres du cadre : plus de vue vers le jeu des toles. (Une bavette par-dessus le joint gris a ete essayee puis otee : porte ouverte, elle coupait le gros joint sur 240 mm.)"""
    a, b, av, ep = FOND; l = C_.stations(20.0); x = np.r_[np.linspace(*NICHE_F[:2], 7), np.linspace(*NICHE_F[2:], 7)]; l = np.sort(np.r_[l[[np.abs(x - v).min() > 4 for v in l]], x]); h = 8.0 - av + 28.2 * lisse_(l, *NICHE_F[:2]) * (1 - lisse_(l, *NICHE_F[2:])); p = tend(np.stack([IN_(l, t, h + d) for t, d in ((a, 0), (b - .4, 0), (b, ep / 2), (a, ep))], 1), FOND_FIN, True, vers=_dehors(l), angle=50)          # pied cache dans le chant : pas de face
    l = np.linspace(*L_LANGUETTE, 24); p = p + tend(np.stack([EX(l, e, x) for e, x in ((-3.4, 1.7), (-.8, 1.75), (-.55, 2.0), (-.8, 2.35), (-3.4, 2.5))], 1), FOND_FIN, False, True, angle=50, bouts=True)
    return [dict(p=p, nom="PP_FOND_JOINT", os_=PP, atlas="P", densite=.7, eclate=(9, 0, 0), ref="[E] ; REFERENCES § 2 : fond noir", libelle="Lèvre noire de la porte : elle ferme le fond du jeu derrière le joint de l'entourage, et le bas au droit du marchepied")]


# ================================================================== ferrures de la porte
def vis_laiton(r=6.0, z=0.0, n=12):
    """vis a tete hexagonale sur sa rondelle, en pouces"""
    k = r / MM; return X.lisse(revolution([(-.02, k * 1.22), (.022, k * 1.22), (.034, k * 1.12), (.034, k * .8)], n, DORE, seuil=40) + X.bloc(cercle(0, 0, k * .98, 6), .030, .030 + k * .72, .018, DORE) + revolution([(.028 + k * .72, k * .52), (.034 + k * .72, k * .46), (.034 + k * .72, 0)], 10, DORE, seuil=40), 40)


def _plaque(N_, l, u, P, z0, z1, c, fin, trous=()):
    """plaque de contour P (mm, repere de la nappe) posee sur la nappe"""
    return X.bloc([(x / MM, y / MM) for x, y in P], z0 / MM, z1 / MM, c / MM, fin, trous=[[(x / MM, y / MM) for x, y in t] for t in trous]).T(N_.M(l, u))


def _pm(P): return [(x / MM, y / MM) for x, y in P]
def _poly(L, H, r, cx=0.0, cy=0.0, pas=30): return X.rect(L, H, r, cx, cy, pas)


def pose_v(p, N_, L_): return somme([p.T(N_.M(l, u) @ rot("Z", 29.0 * i)) for i, (l, u) in enumerate(L_)])


VIS_PORTE = [(60, .80), (330, .80), (640, .80), (935, .78), (1168, .80), (1590, .86), (1812, .87), (1925, .85), (2070, .82), (2395, .72), (2700, .75)]          # une dizaine [M] n° 82 ; places d'apres hahf_pilote pour l'arriere, [E] ailleurs


def cone_pion(z0, z1, r, z_c):
    """pion d'acier a bout conique, en mm : fut de z0 a z_c, cone jusqu'a z1"""
    f = lambda z, q: (z / MM, q / MM); return X.lisse(revolution([f(z0, 0), f(z0, r), f(z_c, r), f(z_c + .8, r * .93), f(z1 - 1.6, r * .40), f(z1 - .4, r * .26), f(z1, 0)], 18, "acier_poli", seuil=25), 40)


def ferrures_porte():
    R = trous_tranche(); fe = Piece(); L = []
    for k in S_PENE: fe = fe + logis(TR_, k)
    # embase noire a quatre vis autour des fentes arriere et bas : la fente y est bordee d'un cadre
    for k, (a, b, r) in (("PP_PENE_AR", (72, 29, 7)), ("PP_PENE_BAS", (72, 34, 14))):
        l, u = S_PENE[k]; s = FENTE[k]; fe = fe + _plaque(TR_, l, u, _poly(a, b, r, DX), -1.0, 1.6, .7, "plastique_noir", [_poly(s[0] - 3, s[1] - 3, s[2] - 1.4, DX)])
    # pion conique dans son puits, bague laiton, embase noire
    l, u = CENTREUR; M = TR_.M(l, u); fe = fe + fond_trou(TR_, R["centreur"], 20.0); f = lambda *a: [(z / MM, r / MM) for z, r in a]; fe = fe + (X.lisse(revolution(f((-1, 20.5), (1.2, 20.5), (2.0, 19.7), (2.0, 15.2), (1.2, 14.2), (-6, 14.0)), 28, "plastique_noir", seuil=40), 50) + revolution(f((-20, 11.0), (-5.0, 11.0), (-4.0, 10.2), (-4.0, 7.2)), 20, DORE, seuil=40)).T(M) + cone_pion(-20, 11.0, 6.6, -1.0).T(M)
    # raccord d'air : bague grise, tamis noir en retrait
    l, u = ANNEAU; M = TR_.M(l, u); fe = fe + X.lisse(revolution(f((-6, AN_R - 3.2), (-1.0, AN_R), (2.6, AN_R), (4.2, AN_R - 1.4), (4.4, AN_R - 3.5), (3.6, AN_T + 1.4), (2.0, AN_T), (-4.5, AN_T - .4), (-4.5, 0)), 40, "gris_boitier", seuil=40, fins=["gris_boitier"] * 7 + ["noir_mat"]), 45).T(M); _tamis(M, -4.3, "pp_tamis", "PP_FERRURES_PORTE")
    # ferrure a quatre vis et sa fourche en C, ouverte vers la cabine : a l'ouverture, le doigt du cadre en sort par la
    l = FERRURE[0]; u = float(TR_.w(l)) * .50; h = 20.0; P = [(-29, -h + 2), (-26, -h), (-17, -h), (-13, -h + 4.5), (13, -h + 4.5), (17, -h), (26, -h), (29, -h + 2), (30.5, -h + 8), (28.5, -2), (28.5, 3), (30.5, h - 8), (29, h - 2.5), (25, h), (17, h), (13, h - 3), (-13, h - 3), (-17, h), (-25, h), (-29, h - 2.5), (-30.5, h - 8), (-28.5, 3), (-28.5, -2), (-30.5, -h + 8)]
    fe = fe + _plaque(TR_, l, u, P, -1.0, 2.6, 1.0, "acier_phosphate"); a = np.radians(np.linspace(-52, 232, 17)); C1 = [(13.0 * math.cos(t), 13.0 * math.sin(t)) for t in a] + [(6.6 * math.cos(t), 6.6 * math.sin(t)) for t in a[::-1]]; fe = fe + X.lisse(_plaque(TR_, l, u + 1.5, C1, 2.0, 9.0, 1.1, "acier_phosphate"), 45) + _plaque(TR_, l, u + 1.5, cercle(0, 0, 6.4, 16), 2.0, 3.0, .2, "fond_vis")
    v = vis_laiton(3.6, n=10); fe = fe + somme([v.T(TR_.M(l, u) @ tra(x / MM, y / MM, 2.6 / MM) @ rot("Z", 17 * i)) for i, (x, y) in enumerate(((-22, -h + 7.5), (22, -h + 7.5), (-22, h - 7.5), (22, h - 7.5)))])
    fe = fe + pose_v(vis_laiton(5.2), TR_, [(l, float(TR_.w(l)) * f_) for l, f_ in VIS_PORTE])
    petites = vis_laiton(2.6, n=8); fe = fe + somme([petites.T(TR_.M(*S_PENE[k]) @ tra((DX + sx * a) / MM, 0, 1.6 / MM)) for k, a in (("PP_PENE_AR", 31.2), ("PP_PENE_BAS", 31.0)) for sx in (-1, 1)])
    fe = fe + fond_joint(TR_, L_AR) + fond_joint(TR_, L_AV) + fond_encoche(TR_, Q_CORDON[0], 8.0, float(TR_.w(Q_CORDON[0])) - 13.0, float(TR_.w(Q_CORDON[0])) + 2)
    # passages de la tige et du cordon : bague noire, fond noir
    l, u = Q_TIGE; fe = fe + fond_trou(TR_, R["tige"], 26.0)
    M = X.repere(MV.CORDON[1], TR_.n(*Q_CORDON)[0], TR_.M(*Q_CORDON)[:3, 0]); fe = fe + X.bloc(_pm(_poly(13, 9, 2)), -4.5 / MM, -2.6 / MM, .02, "alu_brosse").T(M)
    # semelles des deux bras de charniere sur le caisson
    for l in L_CH: V = np.stack([EX(np.array([l - 19, l - 17.6, l + 17.6, l + 19]), -17.0, d) for d in (30.0, 28.6, 3.4, 2.0)], 1); fe = fe + garde_sens(tend(V, "acier_phosphate", vers=_dehors(np.array([l] * 4))))
    L.append(dict(p=garde_sens(X.lisse(fe, 45)), nom="PP_FERRURES_PORTE", os_=PP, atlas="P", densite=1.2, ouvert=1, eclate=(7, 0, 0), ref="[M] hahf_pilote ; REFERENCES § 3", libelle="Ferrures de la tranche : logements des quatre pênes, ferrure noire à quatre vis et sa fourche, pion conique, raccord d'air, vis laiton, passages de la retenue"))
    noms = {"PP_PENE_AR": "Pêne arrière : doigt basculant qui entre dans le montant arrière", "PP_PENE_HAUT": "Pêne haut du pan oblique : doigt basculant qui entre dans la gâche dorée du haut", "PP_PENE_AV": "Pêne avant du pan oblique : doigt basculant qui entre dans la gâche dorée du bas", "PP_PENE_BAS": "Pêne bas à bout conique : il verrouille le bas de la porte"}
    for k, lib in noms.items(): M = rep_pene(k); L.append(dict(p=doigt(k).T(M), nom=k, os_=k, atlas="P", densite=1.3, eclate=tuple(M[:3, 2] * 6), ref="[M] fentes et doigts vus sur hahf_pilote, t980_pilote_z ; mécanisme [E]", libelle=lib))
    return L


def doigt(k):
    """doigt basculant dessine dans le plan (X, Z) de son pene, mm : bras noir autour de son axe, nez d'acier poli ; pene bas : nez conique"""
    g = G_PENE[k]; (px, pz), (bx, bz) = g["pivot"], g["bout"]; cx, cz = bx - 2.0, -6.0; q = lambda C, e, ch, fin: X.bloc([(x / MM, z / MM) for x, z in X.enveloppe(C, 14)], -e / MM, e / MM, ch / MM, fin, bas=ch / MM).T(rot("X", 90)); a = q([(px, pz, 6.4), (cx, cz, 4.6)], 3.6, .7, "acier_phosphate") + q([(px, pz, 5.2), (px, pz, 5.2)], 4.8, .6, "acier_phosphate") + tige(-6.2 / MM, 6.2 / MM, 2.7 / MM, 10, "visserie", .02).T(tra(px / MM, 0, pz / MM) @ rot("X", 90))
    if k == "PP_PENE_BAS": a = a + cone_pion(cz - 3, bz, 5.2, bz - 9.0).T(tra(bx / MM, 0, 0)) + revolution([((cz + 3) / MM, 5.0 / MM), ((cz + 3) / MM, 6.3 / MM), ((cz + 5.5) / MM, 6.3 / MM), ((cz + 5.5) / MM, 5.0 / MM)], 16, DORE, ferme=True, seuil=40).T(tra(bx / MM, 0, 0))
    else: a = a + q([(cx, cz, 4.4), (bx - .6, bz - 6, 4.0), (bx - 1.0, bz - 3.2, 3.2)], 4.0, .9, "acier_poli")
    return X.lisse(a, 40)


def _tamis(M, z, nom, sur):
    import dessins_fus_porte_pilote as DE
    n = M[:3, 2]; l, h = DE.TAILLES["pp_tamis"]; k = 2 * (AN_T - .6) / MM / l; DECORS.append(dict(nom=nom, sur=sur, o=tuple(M[:3, 3] + n * (z / MM)), n=tuple(n), x=tuple(M[:3, 0]), l=l * k, h=h * k, forme="disque", rug=.45, met=.6, libelle="Tamis du raccord d'air", ref="[M] hahf_pilote ; maille [E]"))


# ================================================================== cadre fixe
SEUIL = (2098.0, 2345.0); Y_SEUIL, X_NEZ = -11.40, 19.5; MARCHE_A = (-124.1, -117.7)          # bac du seuil ; echancrure du marchepied replie [D]


def prises():
    """par pene : axe du doigt porte fermee, repere G de la gache (Z contre le doigt, vers la baie ; Y vers la tole ; origine sur la face du cadre) et jeu entre la tranche et le cadre (mm)"""
    R = {}
    for k in S_PENE:
        M = rep_pene(k); o = (M @ [G_PENE[k]["bout"][0] / MM, 0, 0, 1])[:3]; z = M[:3, 2]; g = np.arange(0, 60, .1); best = None; l0 = S_PENE[k][0]
        P = o + np.outer(g, z) / MM; dmin = 1e9
        for N_ in (CL, BN):
            l = np.arange(l0 - 30, l0 + 30, 1.0)
            for i in range(0, len(g), 4):
                q = N_.pied(P[i], l0 - 30, l0 + 30); d = np.linalg.norm(N_.p(*q)[0] - P[i])
                if d < dmin and 0.5 < q[1] < N_.w(q[0]) - .5: dmin, best = d, (g[i], q, N_)
        G = np.eye(4); G[:3, 2] = -z; G[:3, 1] = M[:3, 1]; G[:3, 0] = np.cross(G[:3, 1], G[:3, 2]); G[:3, 3] = o + z * best[0] / MM; R[k] = dict(M=M, G=G, jeu=float(best[0]), q=best[1], N=best[2], tip=G_PENE[k]["bout"][1] - float(best[0]))
    return R


def fond_joint(N_, l, larg=5.0, dz=4.0):
    """bande noire derriere le joint de 1,5 mm entre clair et sombre"""
    q = np.array([l - larg, l, l + larg]); w = N_.w(q); return garde_sens(tend(np.stack([N_.p(q, w * f) - N_.n(q, w * np.clip(f, .02, .98)) * (dz / MM) for f in np.linspace(0, 1, 7)], 1), "noir_mat", vers=N_.n(q, w * .5)))


def fond_encoche(N_, l, d, u0, u1, prof=14.0):
    """fond noir d'une echancrure ouverte sur un bord"""
    c = _rec(N_, l, (u0 + u1) / 2, 2 * d + 2, u1 - u0 + 2, 5, 0, 3); return fond_trou(N_, c, prof)


_PR = {}
def PR():
    if not _PR: _PR.update(prises())
    return _PR


GACHES = ("PP_PENE_HAUT", "PP_PENE_AV", "PP_PENE_AR"); GACHE = (32.0, 9.0, 34.0)                                                                  # demi-longueur de la decoupe des gaches, son bord cabine et sa largeur
DOIGT_C = (1308.0, .62)                                                               # doigt chrome, en face de la fourche (part de la largeur totale du cadre)


def _u_tot(k):
    """abscisse en travers (mm depuis le bord cabine) de la prise k, clair puis noir comptes a la suite"""
    p = PR()[k]; l, u = p["q"]; return l, (u if p["N"] is CL else float(CL.w(l)) + u)


def encoches():
    """decoupes des gaches dans le clair et dans la bande noire"""
    A, B = [], []
    for k in GACHES:
        l, u = _u_tot(k); w = float(CL.w(l)); lo = GACHE[1]; hi = min(lo + GACHE[2], w + float(BN.w(l)) - 3.6); A.append((l, GACHE[0], lo)); B.append((l, GACHE[0], -(hi - w)))
    return A, B


def cadre():
    L = []; av = L_AV - TOUR; A, B = encoches(); p = PR(); T_ = lambda N_, k: [_rec(N_, *p[k]["q"], 46, 20, 5)] if p[k]["N"] is N_ else []
    B_ = lambda q: [q] if q is not None else []; ot = lambda N_, l, f, r: (l, f * float(CL.w(l) + BN.w(l)) - (0 if N_ is CL else float(CL.w(l))), r)
    m = etale(CL, bande(CL, av + .75, L_AR - .75, A), r=2.4, prof=7.0, fin=FIN_HAUT)
    L.append(dict(p=("maille", m), nom="PP_HABILLAGE_CLAIR", os_=FU, atlas="P", densite=1.0, detail="GARNITURE", ouvert=1, eclate=(-6, 0, 0), ref="[M] n330kt_XF ; [P] réf. 05, 06", libelle="Habillage clair du haut de la baie, à arête arrondie, découpé d'équerre au droit des deux gâches"))
    la = _anneau_cadre(); m1 = etale(CL, bande(CL, L_AR + .75, SEUIL[0]), T_(CL, "PP_PENE_BAS") + ([_rond(*la[:2], AN_R - 3, 28)] if la[2] is CL else []), r=2.4, prof=7.0, fin=FIN_BAS); m2 = etale(CL, bande(CL, SEUIL[1], L_AV - .75, [(Q_CC[0], 9.0, float(CL.w(Q_CC[0])) - 13.0)]), r=2.4, prof=7.0, fin=FIN_BAS)
    L.append(dict(p=("maille", m1 + m2), nom="PP_HABILLAGE_GRIS", os_=FU, atlas="P", densite=1.0, detail="GARNITURE", ouvert=1, eclate=(-6, 0, 0), ref="[M] hahf_pilote", libelle="Habillage du bas des deux montants, dans le ton des parois basses ; échancrure du cordon de retenue"))
    q = etale(BN, bande(BN, SEUIL[1], TOUR + SEUIL[0], [(l + (TOUR if l < SEUIL[0] else 0), d, u) for l, d, u in B], u0=-4.0), [c + [TOUR, 0] for k in ("PP_PENE_BAS",) for c in T_(BN, k)] + ([_rond(la[0] + TOUR, la[1], AN_R - 3, 28)] if la[2] is BN else []), r=1.0, prof=4.0, maille=(40.0, 14.0), narc=2, fin="noir_satin")
    e = [v for l in L_CH for v in (l - 13.9, l - 13.7, l + 13.7, l + 13.9)]; l = _st(18.0, e); d = D0(l); ent = np.min([np.abs(l - c) for c in L_CH], 0) < 13.8; V = np.stack([EX(l, 1.0, np.where(ent, np.minimum(29.0, d - .3), 1.35)), EX(l, 1.4, np.maximum(d + 1.5, 3.4))], 1); a = garde_sens(tend(V, "noir_satin", True, vers=-_dehors(l)))
    L.append(dict(p=("maille+piece", q, a), nom="PP_CADRE", os_=FU, atlas="P", densite=.8, ouvert=1, eclate=(3, 0, 0), ref="[M] n330kt_XF ; [P] réf. 01, 05", libelle="Paroi noire de la baie : bande en retrait derrière l'habillage, entailles des deux charnières"))
    l = _st(18.0); d = D0(l); k = 1 - .35 * plonge(l); S = ((3.8, .1), (.4, .1), (-1.35, 1.4), (.7, 3.9), (-1.35, 5.8), (.7, 8.2), (-1.35, 10.2), (3.0, 13.8), (7.0, 16.9), (7.6, 13.0)); V = np.stack([EX(l, e if e > 0 else e * k, d + x) for e, x in S], 1)
    L.append(dict(p=tend(V, "joint_caoutchouc", True, True, angle=55), nom="PP_CADRE_JOINT", os_=FU, atlas="P", densite=.9, eclate=(5, 0, 0), ref="[M] n330kt_XF ; [P] réf. 05, 06, 07", libelle="Joint noir à trois lèvres, continu, juste derrière la tôle"))
    L.append(dict(p=garde_sens(vis_cadre()), nom="PP_CADRE_VIS", os_=FU, atlas="P", densite=.8, niv=2, ouvert=1, eclate=(1, 0, 0), ref="[P] réf. 01, 05", libelle="Rangée régulière de petites vis de la bande noire, au pas de 15 mm")); return L + seuil()


def _anneau_cadre():
    """place de la bague d'air du cadre, en face de celle de la porte : (l, u, nappe)"""
    o = TR_.p(*ANNEAU)[0]; z = TR_.n(*ANNEAU)[0]; b = min(((np.linalg.norm(N_.p(*q)[0] - (o + z * g / MM)), q, N_) for N_ in (CL,) for g in np.arange(4, 40, 2.) for q in [N_.pied(o + z * g / MM, ANNEAU[0] - 60, ANNEAU[0] + 60)]), key=lambda v: v[0]); l, u = b[1]; return l, float(CL.w(l)) / 2, CL


def vis_cadre():
    r = 2.5 / MM; v = revolution([(-.006, r * 1.45), (.046, r * .95), (.054, 0)], 7, "acier_phosphate", seuil=60); M = []; A, B = encoches(); evite = [(l % TOUR, d + 6) for l, d, _ in B] + [(PR()[k]["q"][0], 40) for k in ("PP_PENE_BAS",)] + [(DOIGT_C[0], 24), (Q_CC[0], 14), (Q_TC[0], 26)]
    for l in np.arange(SEUIL[1] + 9, TOUR + SEUIL[0] - 8, 15.0):
        x = l % TOUR
        if any(abs((x - c + TOUR / 2) % TOUR - TOUR / 2) < d for c, d in evite): continue
        M.append(BN.M(x, float(BN.w(x)) * .55))
    return somme([v.T(m) for m in M])


def seuil():
    """bac du seuil : tole nue a y -11,40, bord releve sous le joint, joues d'equerre aux deux bouts ; echancre devant le marchepied replie, ou le nez avance dans la cabine"""
    l = np.arange(SEUIL[0], SEUIL[1] + 1, (SEUIL[1] - SEUIL[0]) / 26); E = EX(l, 5.0, D0(l) + 15.0); A = _cA(l); n = len(l); po = lambda P, y: np.stack([P[:, 0], np.full(n, y), P[:, 2]], 1); e2 = E.copy(); e2[:, 0] -= .10; a2 = A + (E - A) * .10
    ma = (A[:, 2] > MARCHE_A[0]) & (A[:, 2] < MARCHE_A[1]); fl = np.stack([E, po(e2, Y_SEUIL + .05), po(e2 - [.06, 0, 0], Y_SEUIL), po(a2, Y_SEUIL)], 1); p = tend(fl, "z_alu_rail", vers=(0, 1.0, 0), angle=30)
    i = np.nonzero(ma)[0]; i0, i1 = i[0], i[-1]
    for a, b in ((0, i0), (i1, n - 1)):                                                # contremarche, hors de l'echancrure
        s = slice(a, b + 1); p = p + tend(np.stack([po(a2, Y_SEUIL)[s], A[s]], 1), FIN_BAS, vers=(1.0, 0, 0))
        if a: p = p + tend(np.stack([po(a2, Y_SEUIL)[s], A[s]], 1) - [.03, 0, 0], FIN_BAS, vers=(-1.0, 0, 0))          # son dos se voit de la cabine, porte fermee, par l'echancrure de l'entourage
    s = slice(i0, i1 + 1); z = po(a2, Y_SEUIL)[s]; x = lambda v, y: np.stack([np.full(len(z), v), np.full(len(z), y), z[:, 2]], 1); p = p + tend(np.stack([z, x(X_NEZ + .06, Y_SEUIL), x(X_NEZ, Y_SEUIL - .06), x(X_NEZ, Y_SEUIL - .34), x(X_NEZ + .08, Y_SEUIL - .40), x(21.4, Y_SEUIL - .40)], 1), "z_alu_rail", vers=(-.4, 1.0, 0), angle=30)
    for i, sg in ((i0, 1), (i1, -1)): q = [A[i], po(a2, Y_SEUIL)[i], po(a2, Y_SEUIL - .4)[i], A[i] - [.03, 0, 0]]; p = p + tend(np.array([[q[0], q[1]], [q[3], q[2]]]), FIN_BAS, vers=(0, 0, sg * (A[i1, 2] - A[i0, 2])))
    for i, li, sg in ((0, SEUIL[0], 1), (n - 1, SEUIL[1], -1)):                          # joues : de la section courante du cadre au fond du bac
        li = np.array([li]); c = np.concatenate([_cA(li), _cM(li), _cN(li), _cE(li)]); b = np.array([po(a2, Y_SEUIL)[i], po(a2 * .5 + e2 * .5, Y_SEUIL)[i], po(a2 * .4 + e2 * .6, Y_SEUIL)[i], po(e2, Y_SEUIL)[i]]); p = p + tend(np.stack([c, b], 1), "noir_satin", vers=(E[n // 2] - E[i]) * [0, 0, 1])
    return [dict(p=garde_sens(X.lisse(p, 30)), nom="PP_SEUIL", os_=FU, atlas="P", densite=1.0, ouvert=1, eclate=(2, -6, 0), ref="[R] [M] réf. 01", libelle="Seuil de la porte pilote : bac plat en tôle nue où pose le marchepied, contremarche dans le ton du bas")]


# ================================================================== gaches et ferrures du cadre
def _cote_tot(l, u):
    """points et normales de la face du cadre, clair puis noir, u compte depuis le bord cabine"""
    l, u = np.asarray(l, float), np.asarray(u, float); w = CL.w(l); c = u < w; P, N = np.zeros((len(l), 3)), np.zeros((len(l), 3))
    if c.any(): P[c], N[c] = CL.p(l[c], u[c]), CL.n(l[c], u[c])
    if (~c).any(): P[~c], N[~c] = BN.p(l[~c], (u - w)[~c]), BN.n(l[~c], (u - w)[~c])
    return P, N


Z_PL = 5.0                                                                            # le doigt s'arrete a 5 mm de la platine


def gache(k):
    """platine doree a coins ronds, quatre ecrous sur leurs goujons, bec fendu et vis de reglage a contre-ecrou ; repere G, mm. Le doigt entre dans la fente ; vers la tole, la vis l'arrete"""
    p = PR()[k]; zp = -(p["tip"] + Z_PL); q = lambda P, a, b, c, fin=DORE, t=(): X.bloc([(x / MM, y / MM) for x, y in P], a / MM, b / MM, c / MM, fin, trous=[[(x / MM, y / MM) for x, y in s] for s in t]); yc = GACHE[1] + GACHE[2] / 2 - _u_tot(k)[1] - .6; g = q(_poly(57, 30, 7.5, 0, yc, pas=18), zp - 3, zp, .9); hb = min(-zp - 1.2, 17.0); y0, y1 = -13.0, 15.5
    for s in (-1, 1):                                                                 # deux joues triangulaires, hautes du cote de la tole
        J = [(y0 - 3, 0), (y0, 2.6), (3.5, hb), (y1, hb), (y1, 0)]; g = g + X.bloc([(a / MM, b / MM) for a, b in J], -1.9 / MM, 1.9 / MM, .5 / MM, DORE, bas=.5 / MM).T(tra(s * 8.0 / MM, 0, zp / MM) @ rot("Z", 90) @ rot("X", 90))
    g = g + q([(-6.3, 9.0), (6.3, 9.0), (6.3, y1), (-6.3, y1)], zp, zp + hb, .5)                                  # fond du bec, vers la tole
    zv = zp + Z_PL + 4.0; r_ = tra(0, 0, zv / MM) @ rot("X", -90); g = g + (tige(4.75 / MM, 19.5 / MM, 2.3 / MM, 10, "acier_poli", .02) + X.bloc(cercle(0, 0, 4.4 / MM, 6), 5.6 / MM, 8.6 / MM, .015, DORE, bas=.01)).T(r_) + X.bloc(cercle(0, 0, 4.2 / MM, 6), 15.7 / MM, 18.4 / MM, .015, DORE).T(r_)
    e = X.lisse(revolution([(-.01, 6.2 / MM), (.03, 6.2 / MM), (.04, 5.6 / MM), (.04, 3.5 / MM)], 14, DORE, seuil=40) + X.bloc(cercle(0, 0, 5.4 / MM, 6), .035, .195, .02, DORE) + revolution([(.18, 2.7 / MM), (.27, 2.7 / MM), (.29, 2.1 / MM), (.29, 0)], 10, "visserie", seuil=40), 40)
    return (g + somme([e.T(tra(x / MM, y / MM, zp / MM) @ rot("Z", 13 + 31 * i)) for i, (x, y) in enumerate(((-20.5, yc - 7.8), (20.5, yc - 7.8), (-20.5, yc + 7.8), (20.5, yc + 7.8)))])).T(p["G"]), zp


def logement(k):
    """creux noir de la decoupe d'une gache : quatre parois droites jusque derriere la platine"""
    l, u = _u_tot(k); zp = -(PR()[k]["tip"] + Z_PL); a, lo = GACHE[:2]; hi = min(lo + GACHE[2], float(CL.w(l) + BN.w(l)) - 3.6); c = []; q = [(l - a, lo), (l + a, lo), (l + a, hi), (l - a, hi)]
    for i in range(4): c += _coin(q[i - 1], q[i], q[(i + 1) % 4], 5.0, 4)
    c = np.array(c); c = c + _u(c - c.mean(0)) * .8; R = []
    for i in range(len(c)):
        d = c[(i + 1) % len(c)] - c[i]; n = max(1, int(np.linalg.norm(d) / 12)); R += [c[i] + d * j / n for j in range(n)]
    c = np.array(R); P, N = _cote_tot(c[:, 0], c[:, 1]); P = P - N * (3.2 / MM); G = PR()[k]["G"]; h = (P - G[:3, 3]) @ G[:3, 2]; return puits(P, P - np.outer(h - (zp - 2.0) / MM, G[:3, 2]), "noir_mat")


def _pied_cadre(P, l0, l1): return min(((np.linalg.norm(N_.p(*q)[0] - P), q, N_) for N_ in (CL, BN) for q in [N_.pied(P, l0, l1)]), key=lambda v: v[0])[1:]


def _traverse_cadre(P, l0, l1):
    """ou une attache, derriere la face du cadre, sort dans la baie"""
    q, N_ = _pied_cadre(np.asarray(P, float), l0, l1); return q[0], q[1], N_


Q_CC, Q_TC = _traverse_cadre(MV.CORDON[0], 2540, 2700), _traverse_cadre(MV.TIGE[0], 2400, 2560)


def ferrures_cadre():
    fe = Piece(); go = Piece(); L = []; f = lambda *a: [(z / MM, r / MM) for z, r in a]; p = PR()
    for k in GACHES:
        g, _ = gache(k); fe = fe + logement(k)
        if k == "PP_PENE_AR": g.m = ["acier_phosphate" if m == DORE else m for m in g.m]; fe = fe + g          # receptacle arriere : meme construction, noir [P] ref. 01
        else: go = go + g
    L.append(dict(p=garde_sens(X.lisse(go, 40)), nom="PP_GACHES", os_=FU, atlas="P", densite=1.4, ouvert=1, eclate=(4, 2, 0), ref="[P] réf. 05, 06 (n° 80)", libelle="Gâches dorées des deux pênes du pan oblique : platine à coins ronds, quatre écrous, bec fendu et sa vis de réglage"))
    w = float(CL.w(Q_CC[0])); fe = fe + fond_joint(CL, L_AR) + fond_joint(CL, L_AV) + fond_encoche(CL, Q_CC[0], 9.0, w - 13.0, w)
    # receptacles arriere et bas : trou dans la face, plaque noire a quatre vis, axe d'acier contre lequel le doigt s'arrete
    for k in ("PP_PENE_BAS",):
        q = p[k]; l, u = q["q"]; N_ = q["N"]; fe = fe + fond_trou(N_, _rec(N_, l, u, 46, 20, 5), 24.0); s = -1.0 if N_.M(l, u)[:3, 0] @ q["G"][:3, 0] < 0 else 1.0; fe = fe + _plaque(N_, l, u, _poly(60, 31, 6), -1.0, 1.5, .7, "plastique_noir", [_poly(40, 15.5, 4)]) + somme([vis_laiton(2.5, n=8).T(N_.M(l, u) @ tra(x / MM, y / MM, 1.5 / MM)) for x in (-25.2, 25.2) for y in (-10.6, 10.6)])
        fe = fe + tige(-21 / MM, 21 / MM, 1.9 / MM, 10, "acier_poli", .02).T(q["G"] @ tra(0, (7.6 if k.endswith("BAS") else 6.5) / MM, -(q["tip"] - 4.0) / MM) @ rot("Y", 90))
    # doigt chrome dans son logement, en face de la fourche ; douille laiton en face du pion
    for l, (a, b), quoi in ((DOIGT_C[0], (0, 0), "doigt"), (CENTREUR[0], (0, 0), "douille")):
        o = TR_.p(l, float(TR_.w(l)) * .50 + 1.5 if quoi == "doigt" else CENTREUR[1])[0]; z = TR_.n(l, 20.0)[0]; q, N_ = _pied_cadre(o + z * 12 / MM, l - 25, l + 25); M = N_.M(*q)
        if quoi == "doigt": fe = fe + X.lisse(revolution(f((-.6, 13), (.9, 13), (1.5, 12.3), (1.5, 9.2), (.6, 8.6), (.6, 0)), 22, "acier_phosphate", seuil=40) + revolution(f((.4, 5.2), (1.2, 5.2), (2.3, 4.4), (2.7, 2.6), (2.7, 0)), 16, "chrome", seuil=60), 50).T(M)
        else: fe = fe + X.lisse(revolution(f((-.6, 14.5), (1.0, 14.5), (1.6, 13.8), (1.6, 11.0), (.4, 9.4), (.4, 0)), 24, DORE, seuil=40, fins=[DORE] * 4 + ["noir_mat"]), 50).T(M)
    l, u, N_ = _anneau_cadre(); M = N_.M(l, u); fe = fe + X.lisse(revolution(f((-6, AN_R - 3.2), (-.6, AN_R), (1.4, AN_R), (2.2, AN_R - 1.4), (2.0, AN_T + 1.6), (.8, AN_T), (-4.5, AN_T - .4), (-4.5, 0)), 40, "joint_blanc", seuil=40, fins=["joint_blanc"] * 6 + ["noir_mat"]), 45).T(M); _tamis(M, -4.3, "pp_tamis_cadre", "PP_FERRURES_CADRE")
    # bague alveolee du montant avant, a cote de l'echancrure du cordon
    l = Q_CC[0] - 48; M = CL.M(l, float(CL.w(l)) * .62, -3.4); r0, r1 = 9.0, 16.5; fe = fe + X.lisse(revolution(f((2.0, r1), (5.7, r1), (6.3, r1 - .6), (5.6, r1 - 1.4), (5.6, r0 + .8), (6.3, r0), (5.4, r0 - .8), (3.7, r0 - .9), (3.7, 0)), 30, "caoutchouc_noir", seuil=40, fins=["mastic_creme"] * 3 + ["caoutchouc_noir"] + ["mastic_creme"] * 3 + ["caoutchouc_noir"]), 45).T(M)
    pi = Piece(); V, F_, U = [], [], []
    for k, r in enumerate((11.0, 12.8, 14.6)):
        for q in range(round(2 * math.pi * r / 2.9)): t = (q + .5 * (k % 2)) * 2 * math.pi / round(2 * math.pi * r / 2.9); c = np.array([r * math.cos(t), r * math.sin(t)]) / MM; b = len(V); V += [(c[0] + .047 * math.cos(t + v), c[1] + .047 * math.sin(t + v), 5.5 / MM) for v in np.arange(5) * 1.2566] + [(c[0], c[1], 6.5 / MM)]; F_ += [(b + v, b + (v + 1) % 5, b + 5) for v in range(5)]; U += [[(.05 * math.cos(v * 1.2566), .05 * math.sin(v * 1.2566)), (.05 * math.cos((v + 1) * 1.2566), .05 * math.sin((v + 1) * 1.2566)), (0, 0)] for v in range(5)]
    pi.ajoute(np.array(V), F_, U, "caoutchouc_noir"); L.append(dict(p=garde_sens(X.lisse(pi.T(M), 180)), nom="PP_BAGUE_PICOTS", os_=FU, atlas="P", densite=1.2, niv=1, ouvert=1, eclate=(-3, 0, 0), ref="[P] réf. 07", libelle="Picots de la bague de caoutchouc du montant avant"))
    # ferrures des deux charnieres : cadre d'acier autour de l'entaille de la paroi
    for l in L_CH:
        for a, b in ((l - 27, l - 14.2), (l + 14.2, l + 27)): V = np.stack([EX(np.array([a, b]), .2, d) for d in (2.4, 29.0)], 1); fe = fe + garde_sens(tend(V, "acier_phosphate", vers=-_dehors(np.array([a, b])))) + somme([vis_laiton(2.4, n=8).T(X.repere(EX(np.array([(a + b) / 2]), .2, d)[0], -_dehors(np.array([l]))[0])) for d in (9.0, 22.0)])
    q, t = retenue(); fe = fe + q; L.append(dict(p=garde_sens(X.lisse(fe, 45)), nom="PP_FERRURES_CADRE", os_=FU, atlas="P", densite=1.1, ouvert=1, eclate=(-3, 0, 0), ref="[M] n330kt_XF, hahf_pilote ; [P] réf. 01, 05, 07", libelle="Ferrures de l'encadrement : logements des gâches, réceptacles arrière et bas, doigt chromé, douille laiton, bague d'air, ferrures de charnière, chape de la tige")); return L + t


def retenue():
    """tige basse et cordon : memes attaches, meme mouvement (MV.TIGE, MV.CORDON) ; tracees porte ouverte puis ramenees porte fermee par l'inverse de leur pose"""
    P1 = F.matrice(*F.AXES["PORTE_PILOTE"]); A, B = MV.TIGE; l, u, N_ = Q_TC; M = N_.M(l, u); a = np.linalg.inv(M) @ [*A, 1]; fe = _plaque(N_, l, u, _poly(34, 17, 4), -1.0, 1.4, .6, "acier_phosphate") + somme([vis_laiton(2.4, n=8).T(M @ tra(x / MM, 0, 1.4 / MM)) for x in (-12.5, 12.5)]); fe = fe + tige(-5.7 / MM, 5.7 / MM, 1.0 / MM, 10, DORE, .012).T(X.repere(A, M[:3, 0])); h = float(a[2]) * MM; y = float(a[1]) * MM; x = float(a[0]) * MM
    for sx in (-1, 1): fe = fe + X.bloc(_pm(X.enveloppe([(y, h, 2.3), (y, h * .55, 2.6), (y + 2, .5, 4.5), (y - 2, .5, 4.5)], 14)), -.75 / MM, .75 / MM, .4 / MM, "acier_phosphate", bas=.4 / MM).T(M @ tra((x + sx * 4.3) / MM, 0, 0) @ rot("Z", 90) @ rot("X", 90))
    B1 = F.applique(P1, B[None])[0]; Mo = np.linalg.inv(MV.pose_tige(P1)); d = float(np.linalg.norm(B1 - A)); t = (tige(0, d, .062, 12, "alu_brosse", .02) + revolution([(-.10, 0), (-.10, .07), (-.05, .105), (.05, .105), (.10, .075), (.10, 0)], 12, "alu_brosse", seuil=50)).T(X.repere(A, B1 - A)); t.v = F.applique(Mo, np.asarray(t.v, float))
    L = [dict(p=X.lisse(t, 50), nom="PP_CORDON_BAS", os_="PP_CORDON_BAS", atlas="P", densite=1.2, eclate=(2, 0, 3), ref="[M] n330kt_ml_pil", libelle="Tige de retenue basse de la porte, entre une chape de l'encadrement et une fente du chant")]
    A, B = MV.CORDON; Mo = np.linalg.inv(MV.pose_cordon(P1, 1.0)); b = F.applique(P1, B[None])[0]; lc, uc, Nc = Q_CC; g = BN.p(lc, float(BN.w(lc)) * .9)[0]; k = EX(np.array([lc]), -6.5, 36.0)[0]; j = EX(np.array([lc]), -5.5, 12.0)[0]; h = EX(np.array([lc]), -4.5, -5.0)[0]
    s = Nc.p(lc, uc)[0] + Nc.n(lc, uc)[0] * (3.5 / MM); p = X.cable([A, s, g + BN.n(lc, 5.0)[0] * (4.0 / MM), k, j, h, h + .45 * (b - h) + np.array([.03, 0, -.08]), F.applique(P1, EX(np.array([Q_CORDON[0]]), 3.5, D0(Q_CORDON[0]) + 4.0))[0], F.applique(P1, EX(np.array([Q_CORDON[0]]), -8.0, D0(Q_CORDON[0]) + 24.0))[0], b], .085, 8, "gaine_verte", pas=.36); p.v = F.applique(Mo, np.asarray(p.v, float))
    L.append(dict(p=X.lisse(p, 150), nom="PP_CORDON", os_="PP_CORDON", atlas="P", densite=1.2, eclate=(2, 0, 3), ref="[P] n330kt_XF [M] n330kt_ml_pil", libelle="Cordon vert tressé qui retient la porte ouverte ; il sort d'une échancrure de l'habillage")); return fe, L


# ================================================================== assemblage
def _objet(d):
    """les nappes deviennent des objets Blender aux normales exactes, UV en pouces comme les Piece"""
    p = d["p"]
    if not isinstance(p, tuple): return d
    import bpy
    o = K.vers_blender(p[1], d["nom"], motif_mm=MM)
    if len(p) > 2:
        q = objet(p[2], d["nom"] + "_b"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); q.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    for x in o.keys(): del o[x]
    return dict(d, p=o)


def pieces():
    DECORS[:], LIGNES[:], FEUX[:] = [], [], []; applique_mouvement(); return [_objet(d) for d in tranche() + joint_caisson() + fond_noir() + ferrures_porte() + cadre() + ferrures_cadre()]


REMPLACE = ("PP_CAISSON", "PP_JOINT_TUBE", "PP_FERRURES_PORTE", "PP_PENE_AR", "PP_PENE_HAUT", "PP_PENE_AV", "PP_PENE_BAS", "PP_CADRE", "PP_CADRE_JOINT", "PP_HABILLAGE_CLAIR", "PP_HABILLAGE_GRIS", "PP_SEUIL", "PP_GACHES", "PP_FERRURES_CADRE", "PP_BAGUE_PICOTS", "PP_CORDON", "PP_CORDON_BAS")          # pieces de pieces_fus_porte_pilote.py a ne plus prendre
