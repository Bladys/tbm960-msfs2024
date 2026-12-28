# -*- coding: utf-8 -*-
"""Prises de main des deux montants obliques, VERSION 10 (audit du 28/12, point 6). Reference choisie par l'utilisateur : F-HAHF (refonte/porte6/refs/01...), verifiee sur p14 et sur les trois vues du N1253C (video 02, 20, 24). Mesures : retours_copie8/porte/{tri_prise,tri_bouts,mesure_pli}.py. Versions d'avant : pieces6_prise_v1.py a _v8.py et retours_copie8/sauve/pieces6_prise_v9_avant_v10.py (un creux : faux).
Une PLAQUE en trapeze, presque a fleur de la face cabine du montant, nait au pli et avance vers la glace ; ses deux bouts redescendent en biais sur l'ebrasement ; son bord cote glace est une levre arrondie, et SOUS cette levre s'ouvre la fente noire ou passent les doigts. La meme a droite, sur le montant fixe.
  contour()          -> Courbe : ouverture de la glace de porte dans la garniture (vitre_porte, elargie au pli du montant et au coin avant bas). pieces6_porte.vitre_poignee() la rend.
  ebrasement(cote)   -> Maille : tour complet de la glace (1 : porte ; -1 : glace droite), avec la prise et la fente de desembuage. Memes stations que le panneau, donc bord a bord.
  etiquette_prise()  -> dict de DECORS (pose_decor), image pp_etiquette_prise : « HANDLE HERE », a plat sur la face CABINE du montant, au-dessus de la prise, pointe vers elle.      dessine(dossier) ecrit l'image (Pillow, hors de Blender).
  decolle(etiquette, garniture) : ecarte l'etiquette de 0,32 mm au moins de la garniture. APPLIQUE TOUT SEUL : etiquette_prise() branche _branche() sur atlas.pose_decor.
  mesures()          -> chiffres de controle.
Reperes : x = abscisse mm le long de la courbe commune (a gauche elle croit vers le haut du montant, a droite vers le bas) ; t = mm vers le bas du montant ; s = mm sur l'ebrasement depuis le pli du montant, vers la glace ; h = mm au-dessus de l'ebrasement."""
import math
import numpy as np
import peau as K
from peau import Maille, Courbe, IN

HAUT_X = {1: (441.0, -1), -1: (1619.0, 1)}                                            # x du haut du creux, sens de la descente
ECH = {1: 1.0, -1: .93}                                                               # le montant fixe de droite est un peu plus court
S_L, H_L = 50.0, 15.0                                                                 # bord de la levre : distance au pli, hauteur au-dessus de l'ebrasement
L_T, L_S = (-23., -8., -2., 4., 11., 16., 22., 33., 49., 65., 82., 90., 97., 108., 118., 131.), (63.5, 61.4, 60.0, 58.3, 56.0, 54.5, 53.0, 51.7, 50.6, 49.9, 49.1, 48.6, 48.0, 47.0, 45.6, 44.5)          # la levre se rapproche un peu du pli vers le bas : t -> distance au pli, hauteur ; releve sur le bord noir de la fente du F-HAHF (retours_copie8/prise/contour_fente.py)
L_H = 15.0
P_T, P_S, P_H, P_R = (14., 27., 50., 67., 93., 118., 131.), (21.1, 21.4, 22.2, 22.0, 19.8, 15.8, 15.0), 7.0, .15          # pli de la plaque (t comme L_T) : distance au pli du montant, hauteur ; arrondi, en part des deux pans. Une bande courte prolonge la face du montant, puis la plaque est PLATE, parallele a l'ebrasement (F-HAHF x p14 : retours_copie8/prise/tri_pli.py ; retour utilisateur du 28/12, 15 h 17)
D_P = 4.0                                                                             # ou la plaque quitte l'arrondi du pli
PIED_H, COIN_H = ((-19.0, 53.5), (12.5, 16.0)), (16.5, 47.9)          # rampe du haut : deux points (t, d) de son pied, et le coin haut de la face rouge cote fente (F-HAHF)
T_MIN = -27.0                                                                         # la rampe s'arrete la, cote glace (F-HAHF)
BOUT_L, BOUT_P = (-17.0, 13.4, 116.0, 132.0), (27.0, 30.0, 139.0, 142.0)                # t des quatre aretes (pied et haut de la rampe du haut, haut et pied de celle du bas) : a la levre, au pli
ARR = .15                                                                             # arrondi des aretes, en part de la rampe
E_A, E_B = 7.0, 3.6                                                                   # levre : demi-ellipse (vers la glace, demi-epaisseur)
S_PIED = 59.0                                                                         # pied du flanc cote glace, la ou la fente est fermee
G_T, G_S = (-25., -10., 2., 7., 12., 17., 28., 38., 49., 60., 71., 82., 88., 94., 100., 107., 118.), (73.0, 71.0, 67.4, 66.3, 66.2, 65.9, 65.4, 64.8, 64.1, 63.2, 62.2, 61.2, 60.2, 58.2, 56.8, 57.8, 60.0)          # bord de la fente cote glace
L_BA, BARRE = 4.6, "anodise_gris"                                                      # copilote : saillie et matiere du bord de tole sous la levre
G_SD = 74.5                                                                           # copilote : la poche s'ouvre jusqu'au joint de la glace, une tablette la ferme en bas (N1253C, images 05 et 06)
F_H, F_B = 4.6, 99.5                                                                   # ses deux bouts
P_F, R_LG = 7.0, 1.1                                                                  # fond noir sous l'ebrasement ; arrondi du bord cote glace
T0, T1 = -52.0, 172.0                                                                 # etendue du morceau remplace
MAT, NOIR = "z_sable", "noir_mat"
_M = {}


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)
def _u(v): return K._unit(np.asarray(v, float))


PLI_L, PLI_D = [-60, 0, 110, 205, 285, 350, 430, 500, 560, 590, 625, 682, 760, 836, 875, 2000], [0, 0, 3, 9, 17, 24, 31, 39, 43, 41, 30, 15, 10, 2, 0, 0]          # le pli cabine du montant et du haut est plus loin de la glace que la courbe commune : mesure sur p14 et F-HAHF (retours_copie8/porte/mesure_pli.py)


def pli(l):
    """elargissement (mm) de l'ouverture dans la garniture, lisse sur 60 mm"""
    g = np.linspace(-45, 45, 31); w = np.cos(g / 48 * math.pi / 2) ** 2; return (np.interp(np.asarray(l, float)[..., None] + g, PLI_L, PLI_D) * w).sum(-1) / w.sum()


# ------------------------------------------------------------------ rebord sous la glace : deux plis droits
# (retour du 28/12 sur la copie 9 ; mesure en croisant p14 et N964BL : retours_copie8/rebord/croise.py, dessin.py)
# F2 : la face monte de la ceinture jusqu'a ce pli, sur la peau S ; F1 : pli du haut, ou s'arretent les plaquettes ; entre les deux un pan raide ; de F1 a la glace un appui presque plat
R_F2, R_F1, DX_F = 4.5, 4.0, .36                                                     # longueur de l'arrondi de chaque cote des plis (mm) ; F1 plus pres de la glace que F2 (pouces)
A_REB = (-141.3, -120.35)                                                            # entre ces abscisses le bord de l'ouverture est exactement F2
X_REB = (1178., 1212., 1718., 1742.)                                                 # abscisses sur vitre_porte : la coupe pliee apparait, est pleine, est pleine, a disparu


def y_f2(a): a = np.asarray(a, float); return 11.3 - .18 * (a + 130) + .10 * np.clip(1 - ((a + 130) / 10.5) ** 2, 0, 1)
def h_f(a): return np.interp(a, [-140, -135, -120], [.80, .75, .57])


R_COIN = (1.5, 1.3)                                                                 # arrondis (pouces) du joint interieur : coin avant, coin arriere


def verre6():
    """bord de la glace vu de la cabine : la glace elle-meme (exterieur, inchangee) est bombee de 18 mm en bas, le joint du vrai 960 y est droit (N964BL, p14) ; le joint interieur monte donc de 11 mm au plus aux deux coins et ne garde que 5 mm de fleche. Droite, puis arc tangent a la glace dans chaque coin."""
    v = K.verre("vitre_porte"); q0 = v.q; n = len(q0); y0 = K.exterieur(q0, 12.0)[:, 1]; Z = np.stack([q0[:, 1], y0], 1); pt = lambda a: 12.62 - .178 * (a + 130); cs = 1 / math.hypot(1, .178)
    bas = (y0 < 17.5) & (Z[:, 0] > -146) & (Z[:, 0] < -116.5); r = Z.copy(); t = .13; k = np.flatnonzero(bas & (y0 < 15.5)); L = pt(Z[k, 0]); r[k, 1] = t * np.logaddexp(y0[k] / t, L / t)
    for R, av in ((R_COIN[0], True), (R_COIN[1], False)):
        A = np.linspace(-130, -114 if av else -147, 3000); c = np.stack([A, pt(A)], 1) + R * np.array([.178, 1.0]) * cs; z = np.flatnonzero(bas); dd = np.array([np.linalg.norm(Z[z] - p, axis=1).min() for p in c]); m = int(np.flatnonzero((dd[:-1] >= R) & (dd[1:] < R) & (np.abs(A[1:] + 130) > 7))[0]); C = c[m]; p1 = Z[z[np.argmin(np.linalg.norm(Z[z] - C, axis=1))]]; p0 = C - R * np.array([.178, 1.0]) * cs          # contacts avec la glace et avec la droite
        a0, a1 = sorted((p0[0], p1[0])); s = [i for i in z if (Z[i, 1] < p1[1] and (Z[i, 0] > p0[0] if av else Z[i, 0] < p0[0]))]; w0, w1 = (math.atan2(*(p - C)[::-1]) for p in (p0, p1)); w1 = w0 + (w1 - w0 + math.pi) % (2 * math.pi) - math.pi; s = np.array(s); s = s if len(s) < 2 or s.max() - s.min() < n / 2 else np.sort((s + n // 2) % n) - n // 2; d = np.linalg.norm(Z[s] - p0, axis=1); o = s if d[0] < d[-1] else s[::-1]; w = w0 + (w1 - w0) * (np.arange(len(o)) + .5) / len(o); r[o] = C + R * np.stack([np.cos(w), np.sin(w)], 1)
    k = np.flatnonzero(np.abs(r - Z).sum(1) > 1e-5); q = q0.copy(); q[k, 1] = r[k, 0]; s = q[k, 0].copy(); f = lambda s: K.exterieur(np.stack([s, q[k, 1]], 1), 12.0)[:, 1]
    for _ in range(10): y = f(s); s -= np.clip((y - r[k, 1]) / (f(s + .02) - y) * .02, -.5, .5)
    q[k, 0] = s; return Courbe(q, True, "verre_vitre_porte6")


def _droit(q):
    """bas de l'ouverture ramene sur la droite F2, raccord arrondi aux deux coins"""
    P = K.point(q); y, a = P[:, 1], P[:, 2]; k = np.flatnonzero((y < 16.0) & (a > -144.5) & (a < -117.0)); f = y_f2(a[k]); t = .16; m = t * np.logaddexp(y[k] / t, f / t); w = _s(a[k], A_REB[0] - .1, A_REB[0] + 1.6) * (1 - _s(a[k], A_REB[1] - 1.6, A_REB[1] + .1))
    q = q.copy(); q[k] = K.flanc(m * (1 - w) + f * w, a[k], 1); return q


def _plie(m, l, x, rangs):
    """la nappe de K.ebrasement (rangs + 1 lignes) dont les colonnes du bas prennent la coupe a deux plis"""
    n = len(l); G, N = m.V.reshape(rangs + 1, n + 1, 3).copy(), m.N.reshape(rangs + 1, n + 1, 3).copy(); G, N = G[:, :n], N[:, :n]; w = _s(x, X_REB[0], X_REB[1]) * (1 - _s(x, X_REB[2], X_REB[3])); k = np.flatnonzero(w > 0); P0, P1 = G[0, k], G[-1, k]; M = N[0, k]
    long = np.roll(G[0], -1, 0)[k] - np.roll(G[0], 1, 0)[k]; W = _u(np.cross(M, long)); W *= np.sign((W * (P1 - P0)).sum(1))[:, None]; H = h_f(P0[:, 2]); F = P0 + np.stack([np.full(len(k), DX_F), H, .16 * (P1 - P0)[:, 2]], 1); r2, r1 = R_F2 / IN, R_F1 / IN; c0 = P0 + W * r2; d1 = _u(F - c0); a, b = c0 + d1 * r2, F - d1 * r1; d2 = _u(P1 - F); c = F + d2 * r1; z = np.arange(rangs + 1) * 11.0 / rangs; Q, D = np.zeros((rangs + 1, len(k), 3)), np.zeros((rangs + 1, len(k), 3))
    for j, v in enumerate(z):
        if v <= 3: t = v / 3; Q[j] = (1 - t) ** 2 * P0 + 2 * t * (1 - t) * c0 + t * t * a; D[j] = (2 * (1 - t) * (c0 - P0) + 2 * t * (a - c0)) / 3
        elif v <= 4: Q[j] = a + (b - a) * (v - 3); D[j] = b - a
        elif v <= 7: t = (v - 4) / 3; Q[j] = (1 - t) ** 2 * b + 2 * t * (1 - t) * F + t * t * c; D[j] = (2 * (1 - t) * (F - b) + 2 * t * (c - F)) / 3
        else: Q[j] = c + (P1 - c) * (v - 7) / 4; D[j] = (P1 - c) / 4
    D *= 11.0 / rangs; D0 = np.gradient(G, axis=0)[:, k]; wk = w[k][None, :, None]; G[:, k] = G[:, k] * (1 - wk) + Q * wk; D = D0 * (1 - wk) + D * wk; k2 = np.unique(np.r_[k, (k - 1) % n, (k + 1) % n]); Tg = (np.roll(G, -1, 1) - np.roll(G, 1, 1))
    Nn = _u(np.cross(_u(D), _u(Tg[:, k]))); Nn *= np.sign((Nn * N[:, k]).sum(2))[..., None]; Nn[0] = M; N[:, k] = Nn; lv = np.r_[np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)] * IN; U = m.UV.reshape(rangs + 1, n + 1, 2).copy(); U[:, :n, 1] = lv; U[:, n, 1] = lv[:, 0]; e = lambda A: np.concatenate([A, A[:, :1]], 1).reshape(-1, 3)
    return Maille(e(G), e(N), m.F, U.reshape(-1, 2), m.T)


def nappe_porte(rangs, pas_mm, bord_mm):
    """nappe de l'appui de la porte, sans prise ni fente, a la finesse voulue -> (maille, stations, abscisses sur vitre_porte)"""
    import pieces6_porte as M
    c = M.vitre_poignee(); l = c.stations(pas_mm); x = K.C("vitre_porte").proche(c.a(l))[0]; m = K.ebrasement("vitre_porte6", 12.0, bord_mm=bord_mm(x) if callable(bord_mm) else bord_mm, rangs=rangs, pas_mm=pas_mm, tendre=False); return _plie(m, l, x, rangs), l, x


FERM_L, FERM_D = [0, 800, 835, 870, 900, 935, 970, 1005, 1045, 1090, 2000], [0, 0, 2, 9, 14, 13, 11, 9, 5, 0, 0]          # le haut arriere de l'ouverture est plus ferme que la courbe commune : releve sur F-HAHF (10 mm) et N279SF (25 mm), retours_copie8/porte/mesure_arriere.py


def ferme(l):
    g = np.linspace(-30, 30, 21); w = np.cos(g / 32 * math.pi / 2) ** 2; return (np.interp(np.asarray(l, float)[..., None] + g, FERM_L, FERM_D) * w).sum(-1) / w.sum()


def contour():
    if "ct" not in _M: c = K.C("vitre_porte"); l = c.l[:len(c.q)]; import pieces6_fente as PF; g = PF.recul(l, 1) + pli(l) + pli(l - c.longueur_mm) - ferme(l); q = c.q.copy(); k = np.flatnonzero(abs(g) > 1e-6); q[k] += c.normale(l[k], 4.0) * (g[k] / IN)[:, None]; q = _droit(q); q = np.roll(q, -int(np.argmin(abs(l - 1000.0))), 0); _M["ct"] = Courbe(q, True, "vitre_porte6")          # la courbe part du haut arriere : le coin avant bas (fente) et la prise de main sont loin de sa cout
    return _M["ct"]


def _ordinaire(cote=1):
    """la nappe de K.ebrasement sans detente (cote porte : avec les deux plis du rebord), ses stations, leur abscisse sur la courbe commune, leur nombre"""
    if cote not in _M:
        import pieces6_fente as PF
        if cote > 0: m, l, x = nappe_porte(11, 24, lambda x: PF.bords(x, 1))
        else: l = PF.contour_droite().stations(24); x = K.C("vitre_droite").proche(K.C("vitre_droite6").a(l))[0]; m = K.ebrasement("vitre_droite6", 12.0, bord_mm=PF.bords(x, -1), rangs=11, pas_mm=24, tendre=False)
        _M[cote] = (m, l, x, len(l))
    return _M[cote]


# ------------------------------------------------------------------ plaque, levre et fente
def _courbe(t, T, V, w=4.0):
    """ligne passant par les mesures, sans angle : moyenne ponderee sur 2 w (mm)"""
    g = np.linspace(-2, 2, 25); p = np.exp(-g * g); return (np.interp(np.asarray(t, float)[..., None] + g * w, T, V) * p).sum(-1) / p.sum()


def _coude(x, w=ARR):
    """0 avant 0, 1 apres 1, droite entre les deux, coudes arrondis sur 2 w"""
    g = lambda v: (np.clip(v, -w, w) + w) ** 2 / (4 * w) + np.maximum(v - w, 0); return g(np.asarray(x, float)) - g(np.asarray(x, float) - 1)


class Creux:
    def __init__(s, cote):
        import pieces6_fente as PF
        m, l, x, n = _ordinaire(cote); s.cote = cote; s.x0, s.sg = HAUT_X[cote]; k = ECH[cote]; a, b = sorted((s.x0 + s.sg * T0 * k, s.x0 + s.sg * T1 * k)); s.c = contour() if cote > 0 else PF.contour_droite(); G = m.V.reshape(12, n + 1, 3)
        ok = np.flatnonzero((x > a - 120) & (x < b + 120)); assert (np.diff(ok) == 1).all(); s.ia, s.ib = np.flatnonzero(x[ok] <= a)[-1] + ok[0], np.flatnonzero(x[ok] >= b)[0] + ok[0]; s.l, s.x = l, x
        s.N = PF.Nappe(G, l, None, s.ia - 3, s.ib + 4); assert s.N.e < .02, s.N.e
        s.lg = np.arange(l[s.ia] - 2, l[s.ib] + 2.1, 1.0); s.U = np.linspace(0, 1, 161) ** 1.2; P = np.stack([s.N.p(s.lg, np.full(len(s.lg), u)) for u in s.U]); s.S = np.r_[np.zeros((1, len(s.lg))), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN
        s.k = 1.0 if cote > 0 else float(np.median(s.S[-1])) / 79.0          # a droite l'ebrasement est plus etroit : la prise y est reduite d'autant
        s.tg = s.t(s.lg); o = np.argsort(s.tg); s.ti, s.li = s.tg[o], s.lg[o]; ref = _u(K.normale(s.c.a(s.lg[len(s.lg) // 2:len(s.lg) // 2 + 1])))[0]; s.sn = 1.0 if s.N.n(s.lg[len(s.lg) // 2:len(s.lg) // 2 + 1], np.array([.02]))[0] @ ref > 0 else -1.0
    def t(s, l): return (np.interp(l, s.l[s.ia - 1:s.ib + 2], s.x[s.ia - 1:s.ib + 2]) - s.x0) * s.sg / ECH[s.cote]
    def l_(s, t): return np.interp(t, s.ti, s.li)
    def u(s, l, d):
        """parametre u de la nappe a d mm de l'arete"""
        d = np.broadcast_to(np.asarray(d, float), l.shape); f = np.clip(l - s.lg[0], 0, len(s.lg) - 1.001); i = f.astype(int); f = f - i; return np.array([np.interp(d[k], s.S[:, i[k]] * (1 - f[k]) + s.S[:, i[k] + 1] * f[k], s.U) for k in range(len(l))])
    def large(s, l): return np.interp(l, s.lg, s.S[-1])
    def nu(s, t, d):
        """point de l'ebrasement nu en (t, d), sa normale (vers le milieu de l'ouverture), son u, son l"""
        l = s.l_(t); u = np.clip(s.u(l, d), 0, 1); return s.N.p(l, u), s.sn * s.N.n(l, np.clip(u, .004, .996)), u, l
    def colonnes(s, tl):
        """tl : t des colonnes a la levre -> t(d) des colonnes, qui suivent les quatre aretes en biais"""
        a, b = tl.min(), tl.max(); k = s.k; A, B, C, D = BOUT_L; E = np.array((a, A, B, C, D, b)); i = np.clip(np.searchsorted(E, tl, "right") - 1, 0, 4); f = (tl - E[i]) / (E[i + 1] - E[i])
        def aretes(d):
            """t des quatre aretes a la distance d : les deux rampes sont PLANES, donc leur longueur suit la hauteur de la prise (plan de la rampe : son pied et le haut de la face rouge, F-HAHF)"""
            d = np.asarray(d, float) / k; v = np.clip(d / S_L, 0, 1); h = np.interp(d, (D_P, 21.5, S_L), (0, P_H, L_H)) / L_H; e0, e3 = BOUT_P[0] + (A - BOUT_P[0]) * v, BOUT_P[3] + (D - BOUT_P[3]) * v
            return np.stack(np.broadcast_arrays(a + 0 * d, e0, e0 + np.maximum(h * (B - A), 1.5), e3 - np.maximum(h * (D - C), 1.5), e3, b + 0 * d))
        def T(d):
            e = aretes(d)
            if e.ndim == 1: return e[i] * (1 - f) + e[i + 1] * f
            g = np.arange(len(tl)); return e[i, g] * (1 - f) + e[i + 1, g] * f
        return T
    def haut(s, tl): A, B, C, D = BOUT_L; return _coude((tl - A) / (B - A)) * (1 - _coude((tl - C) / (D - C)))
    def plane(s, tl, lev, pf):
        """la plaque est une vraie face PLATE (trace rouge de l'utilisateur, 28/12, 15 h 38) : levre et pli ramenes dans un meme plan"""
        g = (tl >= BOUT_L[1]) & (tl <= BOUT_L[2]); Q = np.r_[lev[g], pf[g]]; c = Q.mean(0); n = np.linalg.svd(Q - c, full_matrices=False)[2][2]; s.ecart_plan = float(np.abs((Q - c) @ n).max() * IN); f = lambda X: X - ((X - c) @ n)[:, None] * n * (1 - _s(np.maximum(BOUT_L[0] - tl, tl - BOUT_L[3]), 0, 20))[:, None]
        return f(lev), f(pf)
    def rampes(s, tl, lev, pf, T):
        """les deux rampes sont des faces PLANES : chacune passe par son pied (sur l'ebrasement, au droit de la levre) et par le bord de la plaque -> part de la hauteur atteinte en chaque point"""
        L = []
        for pied, bord, p2 in ((PIED_H[0], BOUT_L[1], PIED_H[1]), ((BOUT_L[3], S_L), BOUT_L[2], None)):
            ip = int(np.argmin(abs(tl - bord))); sur = lambda q: s.nu(np.array([q[0]]), np.array([q[1] * s.k]))[0][0]; u = lev[ip]; v = pf[ip]; o = sur(pied)
            if p2 is not None: X, m, _, _ = s.nu(np.array([COIN_H[0]]), np.array([COIN_H[1] * s.k])); u = X[0] + m[0] * L_H * s.k / IN; v = sur(p2)
            n = np.cross(v - u, o - u); L.append((o, n / np.linalg.norm(n)))
        def f(b, c, t):
            r = _s(t, T_MIN, T_MIN + 16.0)
            for o, n in L: e = (c - b) @ n; e = np.where(abs(e) < 1e-7, 1e-7, e); r = r * _coude(np.clip(((o - b) @ n) / e, -4, 5))
            return r
        s.plans = L; return f
    def suit(s, tl, T):
        """les colonnes du maillage suivent les vraies aretes des rampes (pied : la rampe coupe l'ebrasement ; haut : elle coupe la plaque), cherchees a chaque distance d"""
        k = s.k; D = np.arange(D_P, S_L + .1, 2.0); g = np.arange(-45.0, 165.0, .25); R = []
        for d in D:
            b, m, _, _ = s.nu(g, np.full(len(g), d * k)); h = np.interp(d, (D_P, 21.5, S_L), (.6, P_H, L_H)) * k / IN; v = [((o - b) @ n) / (h * (m @ n)) for o, n in s.plans]; u = g < 60
            R.append((np.interp(0, v[0][u], g[u]), np.interp(1, v[0][u], g[u]), g[~u][::-1][np.searchsorted(v[1][~u][::-1], 1)], g[~u][::-1][np.searchsorted(v[1][~u][::-1], 0)]))
        s.tab = D * k, np.array(R).T; return T
    def rangs(s, tl):
        """points (rang, colonne, 3), u et l de chaque point, rangs noirs, colonnes ou la fente est ouverte"""
        T = s.colonnes(tl); r = s.haut(tl); K_ = s.k; D_ = D_P * K_; c = _s(tl, F_H, F_H + 3.2) * (1 - _s(tl, F_B - 3.2, F_B)); w = 1.0; sl, hl = _courbe(tl, L_T, L_S) * K_, np.full(len(tl), L_H * K_); ea, eb = E_A * w, E_B * w; W = s.large(s.l_(T(99.)))
        hors = 1 - _s(tl, BOUT_L[0] - 26, BOUT_L[0] - 6) * (1 - _s(tl, BOUT_L[3] + 6, BOUT_L[3] + 26)); mix = lambda A_, B_, q: A_ * (1 - q)[:, None] + B_ * q[:, None]; P, U, L, noir = [], [], [], []
        def met(p, d, n=0, t=None): _, _, u, l = s.nu(T(d) if t is None else t, d); P.append(p); U.append(u); L.append(l); noir.append(n)
        p0, _, _, _ = s.nu(T(D_), D_); pl, nl, _, _ = s.nu(T(sl), sl); lev = pl + nl * (hl / IN)[:, None]; sf, hf = _courbe(tl, P_T, P_S) * K_, np.full(len(tl), P_H * K_); pf, nf, _, _ = s.nu(T(sf), sf); pf = pf + nf * (hf / IN)[:, None]; lev, pf = s.plane(tl, lev, pf); rampe = s.rampes(tl, lev, pf, T); T = s.suit(tl, T); pl, nl, _, _ = s.nu(T(sl), sl); r = rampe(pl, lev, T(sl)); w = _s(r, .2, 1.0); ea, eb = E_A * w, E_B * w; e1 = _u(lev - pf); lo = _u(np.gradient(lev, axis=0)); e2 = np.cross(lo, e1); e2 = _u(e2 * np.sign((e2 * nl).sum(1))[:, None])
        for d in (0., 1.35 * K_, 2.7 * K_): met(s.nu(T(d), d)[0], d)          # toujours en deca de D_P : au-dela la nappe se replie sur elle-meme (trait sombre en zigzag, 28/12)
        long = np.linalg.norm(lev - pf, axis=1); deb = 1 - ea / IN / long; fin = pf + (lev - pf) * deb[:, None]; dfin = sf + (sl - sf) * deb; ra, rb = pf + (p0 - pf) * P_R, pf + (fin - pf) * P_R; da, db = sf + (D_ - sf) * P_R, sf + (dfin - sf) * P_R; tf = T(sf); tn = tf + (T(sl) - tf) * deb; ta, tb = tf + (T(D_) - tf) * P_R, tf + (tn - tf) * P_R          # abscisses des points de la face : la base est prise juste dessous, sinon les colonnes se croisent la ou la rampe monte (repli, 28/12)
        for q, v in ((0, 0.), (0, .35), (0, .7), (1, 0.), (1, .2), (1, .4), (1, .6), (1, .8), (1, 1.), (2, .3), (2, .62), (2, .86), (2, 1.)):          # bande, pli arrondi, plaque
            if q == 1: c_, d, tc = (x0 * (1 - v) ** 2 + x1 * (2 * v * (1 - v)) + x2 * v * v for x0, x1, x2 in ((ra, pf, rb), (da, sf, db), (ta, tf, tb)))
            else: (u0, u1, v0, v1, t0, t1) = (p0, ra, D_, da, T(D_), ta) if q == 0 else (rb, fin, db, dfin, tb, tn); c_, d, tc = u0 + (u1 - u0) * v, v0 + (v1 - v0) * v, t0 + (t1 - t0) * v
            b_ = s.nu(tc, d)[0]; met(mix(b_, c_, rampe(b_, c_, tc)), d, 0, tc)
        Lr = mix(pl, lev, r); b_ = s.nu(tn, dfin)[0]; Fp = mix(b_, fin, rampe(b_, fin, tn)); ea = np.linalg.norm(Lr - Fp, axis=1) * IN; e1 = _u(Lr - Fp + e1 * 1e-7); e2 = np.cross(lo, e1); e2 = _u(e2 * np.sign((e2 * nl).sum(1))[:, None])          # l'ellipse part du dernier point de la face, dans son axe
        ce = Lr - e1 * (ea / IN)[:, None] - e2 * (eb / IN)[:, None]; dg = (_courbe(tl, G_T, G_S, 2.5) if s.cote > 0 else np.full(len(tl), G_SD)) * K_; ell = lambda z: ce + e1 * (ea / IN * math.sin(z))[:, None] + e2 * (eb / IN * math.cos(z))[:, None]; q0 = ell(math.radians(100)); pi = np.minimum(sl + (S_PIED - S_L) * K_, dg - .6 * K_); fd, fn, _, _ = s.nu(T(pi), pi)
        # apres la levre : (ouvert, noir) ; ferme = flanc arrondi jusqu'au pied ; hors de la prise = nappe nue
        ouv = [(ell(math.radians(z)), 0) for z in (20, 40, 60, 80, 100, 120, 140, 158)] + [(ell(math.pi), 1)]
        if s.cote < 0: z_ = lambda a, b: ce + e1 * (a / IN)[:, None] - e2 * (b / IN)[:, None]; o_ = np.ones(len(tl)); ouv = ouv[:5] + [(z_(ea * .9, eb * .4), 2), (z_(ea + L_BA - 1.2, eb * .4), 2), (z_(ea + L_BA - .3, eb * .4 + .5), 2), (z_(ea + L_BA, eb * .4 + 1.5 * o_), 2), (z_(ea + L_BA - .3, eb * .4 + 2.5), 2), (z_(ea + L_BA - 1.2, eb * .4 + 3.0), 1), (z_(ea * .5, eb * .4 + 3.0), 1)]          # copilote : le bord de tole gris qui depasse sous la levre (N1253C, images 05 et 06)
        b1, n1, _, _ = s.nu(T(sl - 17 * K_), sl - 17 * K_); ouv += [(ell(math.pi) - e1 * (15 / IN) - e2 * (1.0 / IN), 1), (b1 - n1 * (P_F / IN), 1)]
        b2, n2, _, _ = s.nu(T(dg - R_LG), dg - R_LG); nd = int(s.cote < 0); ouv += [(b2 - n2 * (P_F / IN), 1), (b2 - n2 * (1.9 / IN), nd), (b2 - n2 * (R_LG / IN), nd)]
        for z in (35, 65): b, n, _, _ = s.nu(T(dg - R_LG * (1 - math.sin(math.radians(z)))), dg - R_LG * (1 - math.sin(math.radians(z)))); ouv.append((b - n * (R_LG * (1 - math.sin(math.radians(z))) / IN), nd))
        n_ = len(ouv)
        for k, (o, no) in enumerate(ouv):
            if k < 5: fe = ell(math.radians(20 + 20 * k))
            else:
                v = f_ = (k - 4) / (n_ - 4); v = v if s.cote > 0 else min(1.0, 2 * f_); bz = 1 - v; fe = q0 * bz ** 2 + (fd + (q0 - fd) * .18) * (2 * bz * v) + fd * v ** 2          # flanc puis conge au pied
                if s.cote < 0 and f_ > .5: dq = pi + (dg - .4 - pi) * (2 * f_ - 1); fe = s.nu(T(dq), dq)[0]          # copilote : ensuite l'ebrasement nu jusqu'au joint
            dn = sl + (dg - sl) * (k + 1) / (n_ + 1); dn = dn * (1 - hors) + hors * (sl + (W - sl) * .55 * (k + 1) / (n_ + 1)); nu, nn, _, _ = s.nu(T(dn), dn); nu = nu + nn * (r * hl * (1 - np.clip((dn - sl) / (pi - sl), 0, 1)) ** 2 * (1 - hors) / IN)[:, None]; k0 = _s(r, 0, .25);          # au depart de la rampe le flanc nait deja a la hauteur de la plaque : pas de creux le long de la levre
            met(mix(nu, mix(fe, o, c), k0), dn, no)
        de = dg * (1 - hors) + hors * (sl + (W - sl) * .55)
        for f in (0, .3, .62, 1.0): d = de + (W - de) * f; met(s.nu(T(d), d)[0], d, nd)          # copilote : la poche reste sombre jusqu'au joint
        return np.array(P), np.array(U), np.array(L), noir, c


def _couture(A, B, a, b, sens):
    """bande de triangles entre deux files de points (numeros A, B ; abscisses a, b croissantes)"""
    p = q = 0; F = []
    while p < len(A) - 1 or q < len(B) - 1:
        if q == len(B) - 1 or (p < len(A) - 1 and a[p + 1] + a[p] <= b[q + 1] + b[q]): t = [A[p], B[q], A[p + 1]]; p += 1
        else: t = [A[p], B[q], B[q + 1]]; q += 1
        F.append([int(k) for k in (t if sens > 0 else t[::-1])] + [-1])
    return F


def _oriente(m):
    """chaque face tournee du cote de ses normales, sans changer les numeros des points"""
    F = m.F.copy(); V = m.V; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); s = (g * (m.N[F[:, 0]] + m.N[F[:, 1]] + m.N[F[:, 2]])).sum(1) < 0; q = F[:, 3] >= 0; F[s & q] = F[s & q][:, [0, 3, 2, 1]]; F[s & ~q, :3] = F[s & ~q][:, [0, 2, 1]]; return Maille(V, m.N, F, m.UV, m.T)


def _soude(m, tol=.06, tours=4):
    """aux deux bouts de la languette le pli se referme : les points a moins de tol mm d'un meme cote n'en font plus qu'un (le plus petit numero, les points de la nappe ordinaire ne bougent donc pas), les faces ecrasees disparaissent sans laisser de fente"""
    F = m.F.copy(); T = m.T
    for _ in range(tours):
        r = np.arange(len(m.V)); G = np.where(F < 0, F[:, :1], F); e = np.concatenate([np.stack([G[:, k], G[:, (k + 1) % 4]], 1) for k in range(4)]); e = np.unique(np.sort(e[e[:, 0] != e[:, 1]], 1), axis=0); c = e[np.linalg.norm(m.V[e[:, 0]] - m.V[e[:, 1]], axis=1) * IN < tol]
        if not len(c): break
        for a, b in c:
            while r[a] != a: a = r[a]
            while r[b] != b: b = r[b]
            r[max(a, b)] = min(a, b)
        while (r[r] != r).any(): r = r[r]
        H, k = [], []
        for i, f in enumerate(F):
            g = [int(r[j]) for j in f if j >= 0]; g = [v for j, v in enumerate(g) if v != g[j - 1]]
            if len(g) >= 3 and len(set(g)) == len(g): H.append(g + [-1] * (4 - len(g))); k.append(i)
        F, T = np.array(H), T[k]
    return Maille(m.V, m.N, F, m.UV, T)


def ebrasement(cote=1):
    import pieces6_fente as PF
    m, l, x, n = _ordinaire(cote); S = Creux(cote); _M["S", cote] = S; ia, ib = S.ia, S.ib; st = lambda j, i: j * (n + 1) + i; F = [[st(j, i), st(j, i + 1), st(j + 1, i + 1), st(j + 1, i)] for i in range(n) if not (ia - 1 <= i <= ib) for j in range(11)]; T = [MAT] * len(F)
    A, B, C, D = BOUT_L; g = np.arange(l[ia], l[ib] + .1, .25); t = S.t(g); pas = np.interp(t, [T0, A - 14, A - 6, A + 5, A + 9, F_H - 5, F_H - 1, F_H + 7, B + 6, B + 11, F_B - 9, F_B - 6, F_B + 2, C - 6, C + 5, C + 8, D - 7.5, D - 5, D + 6, D + 14, T1], [8, 5, 1.6, 1.6, 2.4, 2.4, .7, .7, 1.1, 5.5, 5.5, .7, .7, 1.1, 1.1, 2.4, 2.4, 1.6, 1.6, 5, 8.0]); q = np.r_[0, np.cumsum(.25 / pas[1:])]; lz = np.interp(np.linspace(0, q[-1], int(math.ceil(q[-1])) + 1), q, g); nz = len(lz); tz = S.t(lz)
    P, Ds, Lz, nr, ouv = S.rangs(tz); R = len(P); No = np.array([S.sn * S.N.n(Lz[j], np.clip(Ds[j], .004, .996)) for j in range(R)])
    # normales : moyenne des faces voisines ponderee par leur aire ; celles de la nappe ordinaire aux deux bouts du morceau
    f = np.cross(P[1:, :-1] - P[:-1, 1:], P[1:, 1:] - P[:-1, :-1]); f = f * np.sign((f[:3] * (No[:3, :-1] + No[1:4, 1:])).sum()); Ac = np.zeros_like(P); Ac[:-1, :-1] += f; Ac[1:, :-1] += f; Ac[:-1, 1:] += f; Ac[1:, 1:] += f; Nn = _u(Ac); mb = (_s(tz, T0 + 4, T0 + 14) * (1 - _s(tz, T1 - 18, T1 - 6)))[None, :, None]; Nn = _u(Nn * mb + No * (1 - mb))
    tot = 12 * (n + 1); z = lambda j, i: tot + (j - 1) * nz + i; Z = np.arange(ia, ib + 1); s = np.r_[np.zeros((1, nz)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN; U = np.stack([Lz[1:], s[1:]], -1).reshape(-1, 2)
    VV, NN, UU = np.r_[m.V, P[1:].reshape(-1, 3)], np.r_[m.N, Nn[1:].reshape(-1, 3)], np.r_[m.UV, U]; E = _couture([st(0, i) for i in Z], [z(1, i) for i in range(nz)], l[Z], Lz[1], 1)
    for c0, c, k, w in ((ia - 1, ia, 0, 1), (ib + 1, ib, nz - 1, -1)): ub = Ds[:, k].copy(); ub[0], ub[-1] = 0, 1; E += _couture([st(j, c0) for j in range(12)], [st(0, c)] + [z(j, k) for j in range(1, R)], np.linspace(0, 1, 12) ** 1.25, np.maximum.accumulate(ub), w)
    F += E; T += [MAT] * len(E); noir = np.minimum(ouv[:-1], ouv[1:]) > .12
    for j in range(1, R - 1):
        for i in range(nz - 1): F.append([z(j, i), z(j, i + 1), z(j + 1, i + 1), z(j + 1, i)]); T.append((NOIR, BARRE)[nr[j] - 1] if nr[j] and noir[i] else MAT)
    r = _oriente(_soude(Maille(VV, NN, np.array(F), UU, np.array(T, object)))); r = PF.assemble(r, n, PF.perce(cote, m, l, x)); return K.detend(r)


# ------------------------------------------------------------------ etiquette
L_ET, H_PL, H_PT = 21.0, 15.4, 3.15                                                    # plaque, et pointe tournee vers la languette (mm) : moins de la moitie de la largeur du montant (photo 07)
REDRESSE = .62                                                                       # part du chemin entre « d'equerre au montant » (0) et « de niveau vue du siege » (1)
X_ET = 470.0                                                                          # milieu de l'image le long du montant : la pointe a 17 mm de la languette


def _branche():
    """dans Blender : atlas.pose_decor, que tous les assemblages appellent, passe par decolle() pour cette etiquette-ci et par pieces6_porte.deroule() pour la plaque des limites (les autres ne changent pas)"""
    try: import bpy, atlas
    except ImportError: return False
    f = atlas.pose_decor
    if getattr(f, "prise", False): return True

    def pose_decor(o, d, M, *a, **k):
        r = f(o, dict(d, l=1.2, h=.2) if d["nom"] in ("pp_limites_h", "pp_limites_b", "pp_consignes") else d, M, *a, **k)          # deroule() refait la feuille entiere sur la bande : ici un timbre au centre suffit
        if d["nom"] == "pp_etiquette_prise": bpy.context.view_layer.update(); decolle(r, o)
        if d["nom"] in ("pp_limites_h", "pp_limites_b", "pp_consignes"): import pieces6_porte; pieces6_porte.deroule(r, d)
        return r
    pose_decor.prise = True; pose_decor.__doc__ = f.__doc__; atlas.pose_decor = pose_decor; return True


def etiquette_prise():
    """HANDLE HERE : a plat sur la face CABINE du montant, tournee vers le pilote, au-dessus de la joue ; haut des lettres vers le haut du montant, pointe vers le creux"""
    _branche(); c = K.C("vitre_porte"); po = K.C("porte_pilote"); f = lambda x, d: K.point(c.a(np.array([x])) + c.normale(np.array([x])) * (d / IN))[0]
    t = np.arange(20., 110.); la = float(t[int(np.argmax(po.proche(c.a(np.array([X_ET])) + c.normale(np.array([X_ET])) * (t[:, None] / IN))[1] > -2.0))]); d = float(pli(X_ET)) + 7.0 + L_ET / 2; o = f(X_ET, d); haut = _u(f(X_ET + 25, d) - f(X_ET - 25, d)); z = K.normale(c.a(np.array([X_ET])) + c.normale(np.array([X_ET])) * (d / IN))[0]; z = z * np.sign(z @ (np.array([.32, .566, -3.62]) / .0254 - o)); z = _u(z - (z @ haut) * haut); xx = _u(np.cross(haut, z))
    ray = _u(o - np.array([.32, .566, -3.62]) / .0254); hc = _u(np.array([0, 1., 0]) - ray[1] * ray); x1 = _u(np.cross(hc, z)); x1 = x1 * np.sign(x1 @ xx); g = math.atan2(np.cross(xx, x1) @ z, xx @ x1) * REDRESSE; xx = _u(xx * math.cos(g) + np.cross(z, xx) * math.sin(g))          # lignes presque de niveau, vues de l'oeil du pilote (photo 07)
    return dict(nom="pp_etiquette_prise", sur="PP_GARNITURE_HAUT", o=tuple(o), n=tuple(z), x=tuple(xx), l=L_ET / IN, h=(H_PL + H_PT) / IN, forme="rect", libelle="Étiquette HANDLE HERE : prise de main du montant, face au pilote", ref="Retour de l'utilisateur du 26/12 sur la copie 6, dessin à nous")


def decolle(etiquette, garniture, mm=.36, mini=.32):
    """a appeler dans Blender apres pose_decor, qui pose tout a 0,25 mm suivant l'axe de l'image (0,11 au plus pres sur la paroi courbe) : chaque sommet a mm de la garniture suivant sa normale, puis releve la ou le milieu d'un triangle passerait a moins de mini"""
    from mathutils.bvhtree import BVHTree
    e, g = etiquette, garniture; W = e.matrix_world; b = BVHTree.FromPolygons([g.matrix_world @ v.co for v in g.data.vertices], [tuple(p.vertices) for p in g.data.polygons]); e.data.calc_loop_triangles(); T = [tuple(t.vertices) for t in e.data.loop_triangles]; ax = sum((W.to_3x3() @ p.normal for p in e.data.polygons), (W @ e.data.vertices[0].co) * 0).normalized(); P = [W @ v.co for v in e.data.vertices]

    def pied(p): q, n, _, _ = b.find_nearest(p); return q, n if n.dot(ax) > 0 else -n
    for i, p in enumerate(P): q, n = pied(p); P[i] = q + n * (mm / 1000)
    for _ in range(12):
        lev = [0.0] * len(P)
        for t in T:
            for a in range(7):
                for c in range(7 - a): w = (1 - (a + c) / 6, a / 6, c / 6); p = P[t[0]] * w[0] + P[t[1]] * w[1] + P[t[2]] * w[2]; q, n = pied(p); m = mini - (p - q).dot(n) * 1000; [lev.__setitem__(k, max(lev[k], m * .6)) for k, u in zip(t, w) if m > 0 and u > .15]
        if max(lev) <= 0: break
        P = [p + ax * (d / 1000) for p, d in zip(P, lev)]
    i = W.inverted()
    for v, p in zip(e.data.vertices, P): v.co = i @ p
    e.data.update()


def dessine(dossier):
    """pp_etiquette_prise.png, 500 points par pouce : plaque noire a coins ronds, deux lignes de capitales claires, pointe en bas"""
    import os
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = 500 / IN * 4; L, H, Hp = 60.0, 44.0, 9.0; w, h = L, H + Hp;          # dessinee en 60 x 53, posee a L_ET x (H_PL + H_PT), meme rapport
    im = Image.new("RGBA", (round(w * q), round(h * q)), (20, 20, 22, 0)); d = ImageDraw.Draw(im); no, bl = (20, 20, 22, 255), (232, 232, 227, 255); P = lambda *v: [round(k * q) for k in v]
    d.rounded_rectangle(P(0, 0, w, H), round(1.8 * q), fill=no); d.polygon(P(w / 2 - 9.5, H - .1, w / 2 + 9.5, H - .1, w / 2, h - .15), fill=no); pol = r"C:\Windows\Fonts\arial.ttf"
    b = ImageFont.truetype(pol, 1000).getbbox("H", anchor="ls")
    for t, y, cap, larg in (("HANDLE", 20.6, 13.4, 52.0), ("HERE", 38.6, 13.4, 34.5)):
        f = ImageFont.truetype(pol, round(cap * q * 1000 / (b[3] - b[1]))); e = round(.22 * q); g = Image.new("L", (round(f.getlength(t)) + 80, round(cap * q * 1.3)), 0); ImageDraw.Draw(g).text((40, round(cap * q * 1.15)), t, font=f, fill=255, anchor="ls", stroke_width=e, stroke_fill=255); g = g.crop(g.getbbox()); g = g.resize((round(larg * q), g.size[1]), Image.LANCZOS); im.paste(Image.new("RGBA", g.size, bl), (round(w / 2 * q - g.size[0] / 2), round(y * q - g.size[1])), g)
    im = im.resize((round(w / IN * 500), round(h / IN * 500)), Image.LANCZOS); im.save(os.path.join(dossier, "pp_etiquette_prise.png")); return im


def mesures():
    r = {}
    for c in (1, -1):
        if ("S", c) not in _M: continue
        S = _M["S", c]; r[c] = dict(hauteur_levre=H_L, ecart_au_plan_corrige=round(S.ecart_plan, 2), epaisseur_levre=2 * E_B, longueur_levre=round((BOUT_L[2] - BOUT_L[1]) * ECH[c], 1), longueur_au_pied=round((BOUT_L[3] - BOUT_L[0]) * ECH[c], 1), ebrasement=round(float(S.large(np.array([(S.lg[0] + S.lg[-1]) / 2]))[0]), 1))
    return r
