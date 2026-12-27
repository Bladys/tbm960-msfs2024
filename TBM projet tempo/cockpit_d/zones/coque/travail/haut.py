# -*- coding: utf-8 -*-
"""haut.py : garnitures claires : parois hautes, montants, tours de vitres, bloc de plafond."""
from parois import *
# ------------------------------------------------ boucles des vitres et lignes communes (cote gauche x > 0 ; le droit est son miroir)
pt_sa = lambda ya, c: np.array([float(s_y(ya[1], ya[0], c)), ya[0]])
VD = [(-114.57, 14.77), (-132.18, 27.80), (-144.44, 27.28), (-144.37, 14.41), (-116.92, 9.67)]                     # sommets (a, y) de la glace droite
VP = [(-116.79, 13.01), (-135.27, 26.26), (-143.42, 25.87), (-142.62, 14.38), (-119.30, 10.23)]                    # de la glace pilote
PP = [(-114.07, 15.36), (-133.47, 28.75), (-146.42, 28.37), (-146.41, 12.09), (-140.77, -3.86), (-126.97, -11.10), (-116.46, -10.85)]      # de la porte pilote
KPB = [(-24.9, 15.2, -108.2), (-18.9, 28.6, -128.8), (-1.5, 32.2, -121.9), (-1.6, 19.7, -96.7)]
B_PB = Boucle(contour("pare_brise_d"), [sP([p])[0] for p in KPB], .3)
B_VD = Boucle(contour("vitre_droite"), [pt_sa(p, -1) for p in VD], .30)
A_CR, DX_CR = (-120.4, -119.2, -118.1, -117.0, -115.87, -114.74, -113.6, -111.2, -108.7), (0, .05, .22, .70, 1.18, 1.26, 1.06, .66, .40)      # en bas, la crete s'ecarte pour passer derriere la joue de la casquette (croisement des photos D et A)
def _ligne_montant():
    U = np.linspace(.085, .955, 14); q = B_PB(U, pch((U - .04) / .915, [(0, 1.55), (.4, 1.9), (.8, 2.0), (1, 2.1)])); P = peau(q[:, 0], q[:, 1], -2.68); s = np.array([np.interp(p[2], A_CR, DX_CR) for p in P]); P[:, 0] -= s; return P
L_BLOC = Ligne(bord_bloc())                                                                                          # gauche, de l'axe vers l'arriere
_tc = L_BLOC.de(-132.1); PC = L_BLOC(np.array([_tc]))[0]                                                             # coin avant du bloc
L_MONT = Ligne(_ligne_montant())                                                                                     # crete du montant droit, de bas en haut
_e1 = L_MONT(np.array([1.]))[0]; _m = np.array([-1, 1, 1.]); _g = PC * _m
L_PLI = Ligne([_e1, _e1 * .66 + _g * .34 + [0, .10, 0], _e1 * .33 + _g * .67 + [0, .08, 0], _g])                    # du haut du montant au coin du bloc
RES = .09                                                                                                            # ressaut entre la garniture et le bloc
def ressaut(t): return RES * lis((np.asarray(t) - .12) / .15)
class Haussee(Ligne):
    def __init__(self, L, t0, t1): self.c = lambda t: L((t0 + (t1 - t0) * np.asarray(t, float))) + np.stack([0 * np.asarray(t, float), ressaut(t0 + (t1 - t0) * np.asarray(t, float)), 0 * np.asarray(t, float)], -1)
_tar = L_BLOC.de(A_BR)
X_L = np.array([9.6, 8.45, 7.3, 6.15, 5.0, 3.4, 2.4, 1.45, .85, 0])                                                  # colonnes du plafond arriere : elles encadrent les trous des pieces du plafond
RG = np.array([(-134.0, 1), (-135.55, 1), (-137.05, 1), (-138.4, 1), (-139.85, 1), (-141.6, .75), (-144.3, .35), (-146.9, 0), (-148.3, 0), (-149.7, 0), (-150.6, 0), (-151.85, 0), (-153.15, 0), (-154.45, 0), (-155.7, 0), (A_BR, 0), (-157.32, 0), (-159.44, 0), (-161.55, 0), (-163.1, 0), (-164.6, 0), (-166.0, 0), (-167.5, 0), (A_PLAF_AR, 0)])      # rangs : a' sur l'axe, et courbure du rang
def _bord_rang():
    t = np.linspace(_tc, 1, 6001); E = L_BLOC(t); return np.array([t[np.abs(E[:, 2] + w * CB * E[:, 0] ** 2 - a).argmin()] for a, w in RG])
T_RG = _bord_rang(); T_RG[-1] = 1.0; N_BR = 15; T_RG[N_BR] = _tar
_ta = L_BLOC.de(-133.75); FC = np.r_[0, np.array([.36, .70, 1]) * (_ta - _tc) / (_tar - _tc), (L_BLOC.de(-135.4) - _tc) / (_tar - _tc), (T_RG[:N_BR + 1] - _tc) / (_tar - _tc)]      # stations du cote du bloc, du coin avant vers l'arriere, communes au plafond et aux parois
L_COTE = Haussee(L_BLOC, _tc, _tar).mir(); L_ARETE = Haussee(L_BLOC, _tc, 0).mir()                                   # droite
L_AXE = Ligne(np.r_[[L_BLOC(np.array([0.]))[0]], [peau(0.0, a, d) for a, d in ((-125.6, -2.55), (-122, -2.5), (-117, -2.45), (-111, -2.4), (-105, -2.35), (-97.2, -2.3))]])      # milieu du montant central
def _bande():
    """bande haute de la paroi au-dessus du premier hublot, cote gauche : du bord du plafond a Y_BANDE, points (rang, colonne)"""
    T_ = L_BLOC(T_RG[N_BR:]) + [0, RES, 0]; q = sad(T_); a = q[:, 1]; sb = s_y(np.full(len(a), Y_BANDE), a, 1.0)
    for _ in range(8): sb = sb + (Y_BANDE - peau(sb, a, -DG)[:, 1]) * -1.35      # y sur la garniture, pas sur la peau
    k = np.array([0, .34, .60, .81, 1.0]); return np.stack([peau(q[:, 0] + (sb - q[:, 0]) * x, a, q[:, 2] + (-DG - q[:, 2]) * lis(x * 2.2)) for x in k], 1)
G_BANDE = _bande()
_xg = lambda y, a: np.array([float(x_peau(y, a, 1, -DG)), y, a])
_coin_h = [(-155.4, 27.0), (-154.4, 26.45), (-153.5, 25.85), (-152.85, 25.2), (-152.4, 23.8), (A_AR, 20.5), (A_AR, 17.0), (A_AR, 13.6), (A_AR, 10.35)]      # contourne le premier hublot de cabine
L_ARR = Ligne(np.r_[G_BANDE[0], [_xg(y, a) for a, y in _coin_h]] * [-1, 1, 1], casse=(4,))                            # bord arriere, du plafond a la limite beige
a_planche = lambda y: np.where(np.asarray(y) < 4.45, -115.72, np.where(np.asarray(y) < 9.15, -114.58 + .4537 * (np.asarray(y, float) - 6.83) - .06, -113.12 + .1078 * (np.asarray(y, float) - 13.52) - .06))      # face avant de la planche, a 1,5 mm
_f = -114.3
for _ in range(60): _f = float(a_planche(y_limite(_f)))
A_D = np.array([-152.4, -149.5, -146.5, -144.2, -142.4, -139.5, -136.5, -133.5, -131.6, -129.6, -127.6, -125.8, -124.1, -122.4, -120.9, -119.7, -118.6, -117.6, -116.7, _f, _f + .4])      # colonnes du flanc droit, communes au bas du clair et au haut du beige
_al = A_D[:-1]; L_LIM = Ligne(np.stack([-x_peau(y_limite(_al), _al, -1, d_limite(_al)), y_limite(_al), _al], 1))                        # limite clair / beige, vers l'avant
_ll, _mm = L_LIM(np.array([1.]))[0], L_MONT(np.array([0.]))[0]
L_AV = Ligne([_ll, [-23.08, 9.3, float(a_planche(9.3)) + .02], [-23.12, 11.3, float(a_planche(11.3)) + .02], [-23.15, 13.10, float(a_planche(13.10)) + .02], [-23.18, 13.30, -111.7], _mm], casse=(3,))      # bord avant, contre la planche jusqu'au haut de son fond noir (y 13,0), puis derriere la joue de la casquette
T_AV = L_AV.c.t[1:]
N_MT, N_PL = 13, 9; S01 = np.unique(np.round(np.r_[arcs([N_MT, N_PL])[:-1], 1.722, 1.835, 1.945], 9)); T_AXE = np.array([0, .05, .10, .155, .22, .30, .43, .57, .70, .80, .87, .935, 1.0])                                                                                                   # stations sur la crete du montant et sur le raccord avec le plafond
_tx = np.linspace(.05, _tc, 4001); _cx = L_BLOC(_tx); _t0 = float(_tx[np.abs(_cx[:, 0] - 11.30).argmin()]); _t1 = float(_tx[np.nonzero(_cx[:, 0] < 12.995)[0][-1]]); FA = np.r_[0, 1 - (_tc + (_t0 - _tc) * np.arange(1, 4) / 3) / _tc, 1 - _t0 / _tc * np.array([.82, .62, .44, .30, .18, .08, 0])]                                                 # stations du bord avant du bloc, du coin vers l'axe
# ------------------------------------------------ couronnes
def vitre_droite(mir=None):
    B = Boucle(contour("vitre_droite"), [pt_sa(VD[0], -1), pt_sa(VD[1], -1), pt_sa((-134.6, 27.75), -1), pt_sa(VD[2], -1), pt_sa(VD[3], -1), pt_sa(VD[4], -1)], .30); un = lambda U: np.ones(len(U)); tb = lambda U, T_: table_u(B.frac(U), T_)
    h = lambda U: pch(B.frac(U), [(0, 0), (.50, 0), (.75, .09), (.95, .30), (1.05, .43), (1.2, .60), (1.4, .75), (1.65, .82), (2.5, .85), (2.75, .72), (3.0, .22), (3.25, 0), (6, 0)]); lev = lambda U: tb(U, [(0, .38), (1, .24), (2.9, .26), (3.2, .58), (3.8, .58), (4.1, .42), (5, .40), (5.5, .36), (6, .38)])
    pr = lambda U: [(-lev(U) - .16, -.43 * un(U)), (-lev(U) - .15, -.50 * un(U)), (-lev(U) - .02, -.56 * un(U)), (-lev(U), -.58 * un(U)), (-lev(U) + .06, -.66 * un(U)), (.18 * un(U), -1.25 * un(U)), (.52 + .5 * h(U), -1.80 * un(U)), (.80 + .9 * h(U), -2.16 * un(U)), (1.10 + 1.05 * h(U), -2.30 * un(U))]
    mf = lambda U: tb(U, [(0, .74), (.22, .74), (.42, 1), (5.3, 1), (5.75, .84), (6, .74)]); pr = (lambda q: lambda U: [(e, d * (1 - (1 - mf(U)) * min(1, k / 7))) for k, (e, d) in enumerate(q(U))])(pr)
    R = Tour([L_MONT, L_PLI, L_COTE, L_ARR, L_LIM, L_AV]); U = np.r_[S01, 2 + FC[:-1], 3 + L_ARR.c.t[:-1], 4 + L_LIM.c.t, 5 + np.sort(np.r_[T_AV, (np.r_[0, T_AV[:-1]] + T_AV) / 2])]; v = (0, 15, -128)
    anneau("COQ_PAROI_D", "vitre_d_joint", B, R, pr, 3, U, [0, 1, 2, 3], "joint", dv=(1, 3), vers=v); V_ = serre([3, 4, 5, 6, 7, 8, 9, 10, 11], (1, 1, 1, 1, 1, 3, 3, 3)); N = anneau("COQ_PAROI_D", "vitre_d", B, R, pr, 3, U, V_, "creme", dv=(3,), vers=v); i0 = len(S01) + len(FC) - 1; coupe_masque("COQ_PAROI_D", "masque_d", N, (i0, i0 + 8, ix(V_, 8), ix(V_, 11)), -1)
COIN_PB = np.array([(-21.42, -124.98, 2.35), (-20.95, -125.55, 2.27), (-20.5, -126.0, 2.17), (-20.1, -126.4, 2.07), (-19.7, -126.75, 1.97), (-19.3, -127.1, 1.91), (-18.85, -127.48, 1.88), (-18.4, -127.72, 1.84), (-18.0, -127.76, 1.76), (-17.6, -127.62, 1.63), (-17.2, -127.27, 1.48)])      # coin haut lateral du pare-brise : la levre coupe le coin en biais (triangule par l'atelier de l'exterieur)
def pare_brise():
    B = Boucle(contour("pare_brise_d"), [sP([KPB[0]])[0], sP([KPB[1]])[0], sP([(-15.3, 30.3, -127.0)])[0], sP([KPB[2]])[0], sP([KPB[3]])[0]], .3); un = lambda U: np.ones(len(U)); cc = Courbe(COIN_PB[:, :2]); cd = lambda q: np.interp(q, cc.t, COIN_PB[:, 2]); f0, f1 = .823, 1.745
    eL = lambda l: table_u(l, [(0, -.62), (.2, -.72), (.4, -.90), (.6, -1.14), (.823, -1.2), (1.745, -.30), (2, -.42), (2.3, -.80), (2.6, -.62), (2.9, -.36), (3.0, .05), (3.1, .42), (3.5, .60), (4, .62)]); dL = lambda l: table_u(l, [(0, 1.9), (.3, 2.03), (.6, 2.26), (.823, 2.35), (1.745, 1.48), (2, 1.24), (2.5, .92), (2.9, .95), (3.05, 1.9), (3.2, 2.12), (4, 2.05)])
    dg = lambda l: table_u(l, [(0, .62), (1, .7), (1.5, .85), (2, 1.0), (2.9, 1.0), (3.0, .3), (4, .25)]); dd = lambda l: table_u(l, [(0, .50), (1, .42), (1.5, .38), (2, .30), (2.9, .3), (3, .25), (4, .22)])
    def pr(U):
        l = B.frac(U); c = (l > f0) & (l < f1); q = pch(np.clip(l, f0, f1), [(.823, 0), (.884, .25), (.94, .43), (1.13, .505), (1.32, .56), (1.40, .658), (1.47, .751), (1.54, .825), (1.63, .903), (1.745, 1)]);      # chaque point de la levre en face du bord de glace le plus proche
        L = np.where(c[:, None], cc(q), B(U, eL(l))); mm = table_u(l, [(0, .56), (.20, .56), (.36, 1), (3.0, 1), (3.6, .8), (4, .56)]); D = np.where(c, cd(q), dL(l) * mm); g = B(U, 0) - L; g = np.where(c[:, None], unit(g), unit(B(U, 1.0) - B(U, 0))); e0 = B(U, -.10)
        return [(-.045 * un(U), -.50 * un(U)), (-.09 * un(U), -.57 * un(U)), (e0 * .8 + L * .2, -.60 - .10 * D), (L - g * .0, -D + .16), (L + .05 * g, -D), (L + g * dg(l)[:, None], -D - dd(l) * mm)]
    R = Tour([L_MONT, L_PLI, L_ARETE, L_AXE]); U = np.r_[S01, 2 + FA[:-1], 3 + T_AXE]; v = (0, 24, -135)
    for m in (0, 1):
        A = anneau("COQ_PLAFOND", "pb_joint", B, R, lambda W: [(-.10 * un(W), -.36 * un(W))] + pr(W)[1:], 2, U, [0, 1], "joint", vers=v) if not m else miroir(A); C = anneau("COQ_PLAFOND", "pb", B, R, pr, 2, U, serre([1, 2, 3, 4, 5, 6, 7], (1, 3, 3, 2, 3, 4)), lambda u, v: np.where((u > 3) & (v < 3), "joint", "creme"), dv=(3, 4), vers=v) if not m else miroir(C)
        if not m: A.ret = C.ret      # le joint, vertical, prend le sens de la garniture qu'il prolonge
def _angles(T2, melange=.5):
    """angles des points du tour vus du centre, en partie egalises"""
    w = np.unwrap(np.arctan2(T2[:, 1], T2[:, 0])); n = len(w); s = np.sign(w[-1] - w[0]); e = s * np.arange(n) * 2 * math.pi / n; return w * (1 - melange) + (e + (w - e).mean()) * melange
AC_M, YC_M = -150.9, 27.4                                                                                              # centre de la grande coupe du masque (zone sieges)
CARTE = (sad, lambda q: peau(q[:, 0], q[:, 1], q[:, 2]))
def coupe_masque(noeud, ile, N, bloc, c, ac=AC_M, yc=YC_M, da=86.0, ds=64.0, forme="ovale"):
    """trou de la coupe du masque dans la paroi ; da, ds : demi-longueurs en mm le long de l'avion et le long de la paroi"""
    sc = c * 30.0; N.trous.append(tuple(bloc))
    for _ in range(40): sc = sc - (yc - peau(sc, ac, -DG)[1]) * c * 1.0
    k = np.linalg.norm(peau(sc + .5, ac, -DG) - peau(sc - .5, ac, -DG)) * 25.4; ds_, da_ = ds / k, da / 25.4
    def C(pq, T_, r=0.0, dd=0.0):
        q = sad(T_); X = np.stack([(q[:, 1] - ac) / da_, (q[:, 0] - sc) / ds_], 1)
        if forme == "ovale": w = _angles(X); o = np.stack([np.cos(w), np.sin(w)], 1)
        else: m = np.abs(X).max(1); o = X / m[:, None]
        return peau(sc + o[:, 1] * (ds_ - r / k), ac + o[:, 0] * (da_ - r / 25.4), -DG + dd)
    return bague_trou(noeud, ile, N, bloc, C, "creme", 3, lambda pq, T_: C(pq, T_, 1.0, .16), carte=CARTE, direct=True)
def bande_haute():
    import json; d = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/travail/trou_boitier.json", encoding="utf-8")); K = np.array(d["trou"], float); o = K.mean(0); e = np.linalg.svd(K - o)[2]; n_ = e[2] * np.sign(e[2][0]); q = (K - o) @ e[:2].T; h_ = np.roll(q, -1, 0) - q; l_ = np.linalg.norm(h_, axis=1); i_ = np.argsort(-l_)[:4]; nr = np.array([[h_[i][1], -h_[i][0]] / l_[i] for i in sorted(i_)]); nr = np.array([v * np.sign((q @ v).max() + (q @ v).min() + 1e-9 if False else 1) for v in nr]); nr = np.array([v if (q[i] @ v) > 0 else -v for v, i in zip(nr, sorted(i_))]); nr = nr[np.argsort(np.arctan2(nr[:, 1], nr[:, 0]))]; nr = np.array([v for k in range(4) for v in (nr[k], unit(nr[k] + nr[(k + 1) % 4]))]); s_ = np.array([(q @ v).max() + .008 for v in nr])      # octogone juste autour du trou demande par la zone sieges
    O_ = np.array([np.linalg.solve(np.array([nr[k], nr[(k + 1) % 8]]), [s_[k], s_[(k + 1) % 8]]) for k in range(8)]) @ e[:2] + o
    for c, m in ((1, "COQ_PAROI_G"), (-1, "COQ_PAROI_D")): N = grille(m, "bande_h", G_BANDE * [c, 1, 1], "creme", vers=(0, 10, -162), trous=[(1, 3, 2, 4)]); bague_trou(m, "boitier_" + ("g" if c > 0 else "d"), N, (1, 3, 2, 4), O_ * [c, 1, 1], "creme", 1, (O_ + n_ * .16) * [c, 1, 1])
TR = {}
def _trous():
    import json; d = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/sortie/ouvertures.json", encoding="utf-8"))["trous"]; return {k: np.array(v["contour"], float)[:, [0, 2]] for k, v in d.items()}
_ET = np.linspace(0, 1, 6001); _EP = L_BLOC(_ET)[:, [0, 2]]; _EK = __import__("scipy.spatial", fromlist=["cKDTree"]).cKDTree(_EP); R_ROUL = 7.5 / 25.4
def roule(x, a):
    """bord du bloc : la tranche s'arrondit (7,5 mm) et remonte rejoindre la garniture"""
    x, a = np.broadcast_arrays(np.abs(np.asarray(x, float)), np.asarray(a, float)); q = np.stack([x.ravel(), a.ravel()], 1); d, i = _EK.query(q); m = np.nonzero(d < R_ROUL + .05)[0]; r = np.zeros(len(q))
    if len(m):
        best, t = np.full(len(m), 1e9), _ET[i[m]].copy()
        for s in (-1, 0): A = _EP[np.clip(i[m] + s, 0, 5999)]; B = _EP[np.clip(i[m] + s, 0, 5999) + 1]; w = np.clip(((q[m] - A) * (B - A)).sum(1) / np.maximum(((B - A) ** 2).sum(1), 1e-18), 0, 1); e = np.linalg.norm(q[m] - A - (B - A) * w[:, None], axis=1); g = e < best; best[g] = e[g]; t[g] = _ET[np.clip(i[m] + s, 0, 5999)][g] + w[g] / 6000
        r[m] = ressaut(t) * np.clip(1 - best / R_ROUL, 0, 1) ** 2.6
    return r.reshape(x.shape)
def y_bl(x, a): return y_bloc(x, a) + roule(x, a)
D_ROUL = (.045, .13, .30)                                                                                             # rangs de l'arrondi, a partir du bord (po)
def plafond_bloc():
    """bloc central : couronne autour de l'ouverture du panneau superieur, puis nappe arriere percee pour les pieces de la zone plafond"""
    import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); import repere as RP; pl = RP.PLANS["superieur"]
    r = 11.0; v0, v1 = -3.4, 60.8; n_av, n_co, n_la = 7, 5, 5; te = np.r_[_tc * (1 - FA)[::-1], _tc + (_tar - _tc) * FC[1:1 + n_la]]; ext = L_BLOC(te); ape = float(ext[-1, 2] + CB * ext[-1, 0] ** 2); xb = float(ext[-1, 0]); ext = np.r_[ext, bloc(np.r_[[xb - e for e in D_ROUL], X_L], np.full(len(X_L) + 3, ape))]; ext[:, 1] = y_bl(ext[:, 0], ext[:, 2])
    def ouv(e, n, c):      # ouverture elargie de e mm, a la saillie n ; du milieu du bas vers le cote, le coin, puis le haut jusqu'au milieu. c = 1 : gauche de l'avion (u < 0)
        u1 = 280.5 if c > 0 else 284.7; r_ = r + e; cb, ch = (u1 - r, v0 + r), (u1 - r, v1 - r); P = [(u, v0 - e) for u in np.linspace(0, u1 - r, n_av + 1)[:-1]] + [(cb[0] + r_ * math.sin(t), cb[1] - r_ * math.cos(t)) for t in np.linspace(0, math.pi / 2, n_co + 1)] + [(ch[0] + r_ * math.cos(t), ch[1] + r_ * math.sin(t)) for t in (0, math.pi / 4, math.pi / 2)] + [(u, v1 + e) for u in (u1 - r - 7.0, u1 - r - 13.0, u1 - r - 19.0)] + [(x * 25.4, v1 + e) for x in X_L]; return np.array([pl.p(-c * u, v, n) for u, v in P])
    for c in (1, -1):
        X = ext * [c, 1, 1]; L = [ouv(-1.2, .5, c), ouv(-.2, .7, c), ouv(.6, 1.5, c), ouv(1.4, 2.0, c), ouv(9.0, 2.0, c)]; assert len(L[0]) == len(X), (len(L[0]), len(X)); A = L[-1]; mid = A * .45 + X * .55; w = mid - X; w = w / np.linalg.norm(w, axis=1)[:, None]; L += [mid] + [X + w * e for e in D_ROUL[::-1]] + [X]
        for q in L[-5:]: q[:, 1] = y_bl(q[:, 0], q[:, 2])
        N = grille("COQ_PLAFOND", "bloc_av" if c > 0 else "bloc_av_M", np.moveaxis(np.array(L), 0, 1), lambda u, v, nt=len(te), te=te: np.where((v > 8) & (u < nt - 1) & (np.interp(u, np.arange(nt), te) > .15), "noir_mat", "creme"), du=True, dv=True, ku=4, kv=3, vers=(0, 10, -140))
        def fh(U, V, c=c, R0=np.array(L[:5]), X0=X):      # forme haute : le bord suit la courbe exacte entre les stations
            U, V = np.asarray(U, float), np.asarray(V, float); k = np.arange(len(X0)); li = lambda T_: np.stack([np.interp(U, k, T_[:, i]) for i in range(3)], 1); xx = li(X0); g = U < len(te) - 1; xx[g] = L_BLOC(np.interp(U[g], k[:len(te)], te)) * [c, 1, 1]; R_ = [li(q) for q in R0]; md = R_[-1] * .45 + xx * .55; w = md - xx; w = w / np.linalg.norm(w, axis=1)[:, None]; R_ = np.array(R_ + [md] + [xx + w * e for e in D_ROUL[::-1]] + [xx]); j = np.clip(np.floor(V).astype(int), 0, len(R_) - 2); z = (V - j)[:, None, None]; P = np.moveaxis(R_[j] * (1 - z) + R_[j + 1] * z, 0, 1).copy(); h = V >= 5; P[:, h, 1] = y_bl(P[:, h, 0], P[:, h, 2]); return P
        N.f_haut = fh
        if c < 0: N.sym = "bloc_av"
    # nappe arriere, d'un bord a l'autre
    XL = np.r_[X_L, -X_L[-2::-1]]; m = len(XL); nr = len(RG); s_ = np.array([0, .15, .35, .6, 1.0]); UB = np.r_[s_[:-1], np.arange(1, m), m + 1 - s_[::-1]]
    def f(U_, V_):
        U_, V_ = np.asarray(U_, float), np.asarray(V_, float); E = L_BLOC(np.interp(V_, np.arange(nr), T_RG)); w = np.interp(V_, np.arange(nr), RG[:, 1]); xe = E[:, 0]; a0 = E[:, 2] + w * CB * xe ** 2; x = np.broadcast_to(np.interp(U_ - 1, np.arange(m), XL)[:, None], (len(U_), len(V_))).copy(); g = U_ < 1; dq = lambda k: np.stack([np.interp(k, s_, np.r_[0, D_ROUL, max(z - XL[0], .32)]) for z in xe], 1); x[g] = xe[None] - dq(U_[g]); g = U_ > m; x[g] = -(xe[None] - dq(m + 1 - U_[g])); a = a0[None] - w[None] * CB * x ** 2; return np.stack([x, y_bl(x, a), a], -1)
    H_ = _trous(); col = lambda x: 4 + int(np.abs(XL - x).argmin()); rg = lambda a: int(np.abs(RG[:, 0] - a).argmin()); ZT = {"SUP_030_G": (9.6, 5.0, -135.55, -139.85), "SUP_030_D": (-5.0, -9.6, -135.55, -139.85), "SUP_028": (9.6, 5.0, -163.1, -167.5), "SUP_029": (-5.0, -9.6, -163.1, -167.5), "SUP_035": (-1.45, -3.4, -134.0, -137.05), "SUP_033": (-1.45, -3.4, -137.05, -139.85), "NOIR_1": (3.4, 1.45, -135.55, -137.05), "NOIR_2": (3.4, 1.45, -139.85, -141.6), "SUP_027": (.85, -.85, -146.9, -149.7), "SUP_024": (9.6, 5.0, -150.6, -155.7), "SUP_025": (-5.0, -9.6, -150.6, -155.7), "SUP_026": (3.4, -3.4, -150.6, -155.7)}
    B_ = {k: (col(a), col(b), rg(c), rg(d)) for k, (a, b, c, d) in ZT.items()}; M = Nappe("COQ_PLAFOND", "bloc_ar", f, UB, np.arange(nr), lambda u, v: np.where((u < .15) | (u > m + 1 - .15), "noir_mat", "creme"), vers=(0, 10, -140), trous=list(B_.values())); carte = (lambda P: P[:, [0, 2]], lambda q: np.stack([q[:, 0], y_bloc(q[:, 0], q[:, 1]), q[:, 1]], 1))
    Ud, Vd = M.stations(True)
    for k, b in B_.items():
        i0, i1, j0, j1 = b; q = tour_ccw(H_[k], 0, 1); y3 = lambda P, dy=0.0: np.stack([P[:, 0], y_bloc(P[:, 0], P[:, 1]) + dy, P[:, 1]], 1); L_ = []
        for haute in (False, True):
            U_, V_ = (Ud, Vd) if haute else (M.U, M.V); ui, vi = U_[(U_ >= M.U[i0] - 1e-9) & (U_ <= M.U[i1] + 1e-9)], V_[(V_ >= M.V[j0] - 1e-9) & (V_ <= M.V[j1] + 1e-9)]; G = M.f(U_, V_); G = G[np.searchsorted(U_, ui)][:, np.searchsorted(V_, vi)]; O = tour_ccw(np.concatenate([G[:-1, 0], G[-1, :-1], G[:0:-1, -1], G[0, :0:-1]])); c = q if haute else simplifie(q, .3 / 25.4); L_.append(couronne(O, y3(c), y3(c, .12)))
        Double("COQ_PLAFOND", "trou_" + k, L_[0], L_[1], "creme")
def tout(): vitre_droite(); pare_brise(); plafond_bloc(); bande_haute()
if __name__ == "__main__":
    import apercu as A, parois, noyau; tout(); N = noyau.NAPPES; print(sum(n.tris for n in N), boite(N), "coin du bloc", PC.round(2), "haut du montant", _e1.round(2)); A.vues(N, ["photoD", "haut", "montant"], "images/v2_")
