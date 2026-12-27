# -*- coding: utf-8 -*-
"""porte.py : porte pilote vue de l'interieur (POR_013, mobile) et entourage fixe de son ouverture, cote gauche (x > 0)."""
from bas import *
B_PP = Boucle(contour("pilote"), [pt_sa(p, 1) for p in PP], .30)
BVP = Boucle(contour("vitre_pilote"), [pt_sa(p, 1) for p in VP], .28)
Y_LIMP = [(-150, 10.65), (-135.3, 10.65), (-133.4, 10.55), (-131.2, 10.12), (-127.9, 9.42), (-126, 8.98), (-123, 8.39), (-118.75, 7.61), (-116.6, 7.15), (-110, 6.5)]      # limite clair / beige de la porte
D_LIMP = [(-150, -2.72), (-128, -2.72), (-125, -2.85), (-121.5, -3.5), (-119, -4.35), (-117.2, -4.72), (-112, -4.85)]
YT = [(-146, 2.3), (-141.6, 3.08), (-140.66, 3.25), (-135.9, 4.12), (-133.9, 4.45), (-130.7, 5.0), (-129.5, 5.05), (-128.3, 4.88), (-127.1, 4.52), (-125.9, 4.06), (-124.9, 3.78), (-123.6, 3.66), (-122.1, 3.72), (-120.6, 3.85), (-118.5, 4.12), (-116.3, 4.35), (-113, 4.6)]      # crete de l'accoudoir
YB = [(-146, .3), (-141.6, 1.0), (-139.9, 1.26), (-134.6, 2.25), (-132.75, 2.65), (-131.4, 2.80), (-130.2, 2.70), (-129.2, 2.28), (-128.3, 1.68), (-127.3, 1.16), (-126.5, .90), (-125.7, .62), (-124.8, .38), (-122.1, .30), (-119.5, .33), (-116.3, .55), (-113, .8)]      # dessous du boudin
XCP = [(-146, 22.05), (-141.6, 21.95), (-138, 21.75), (-134, 21.5), (-130, 21.3), (-126, 21.05), (-122, 20.95), (-116.3, 20.95)]
XRP = [(-146, 23.42), (-140, 23.52), (-122.4, 23.58), (-120.9, 23.55), (-119.8, 23.42), (-118.6, 22.42), (-117.35, 21.16), (-116.5, 21.10), (-113, 21.08)]
XWP = lambda y: 21.55 + .055 * (-2.1 - np.asarray(y, float)) * -1                                                    # face du vide-poche
a_ar = lambda y: np.interp(y, [-11.1, -3.86, 12.09, 30], [-126.97, -140.77, -146.41, -146.41])                      # bord arriere de l'ouverture
a_av = lambda y: np.interp(y, [-10.85, 15.36], [-116.46, -114.07])
def bord_chant(U, e, d): q = B_PP(U, e); return peau(q[:, 0], q[:, 1], d)
# ---- places le long du contour de la porte (parametre u de B_PP, le meme pour toutes les boucles posees sur ce contour)
_ug = np.linspace(0, 7, 7001); _xg0 = float(B_PP.idx(np.array([0.]))[0]); _yg = np.maximum.accumulate((B_PP.idx(_ug) - _xg0) * B_PP.sens)
def upp(B, U): return np.interp(((B.idx(np.asarray(U, float)) - _xg0) * B_PP.sens) % B_PP.n, _yg, _ug)
def u_de(B, k, up): g = k + np.linspace(1e-6, .99999, 4001); return np.interp(up, upp(B, g), g)      # stations de l'arc k qui tombent aux places up
obl = lambda u: pch(u, [(2.2, 0), (2.42, 1), (2.75, 1), (2.92, .8), (3.1, .62), (3.35, 0)])            # le bord arriere de l'embrasure est oblique (tole PP_CADRE)
FENTES = {"AV": (.340, .3465, .4185, .432), "HAUT": (.682, .6885, .7605, .776), "AR": (2.383, 2.390, 2.500, 2.507)}      # logements des gaches : fin, plein, plein, fin
PLAQ = (2.862, 2.868)                                                                                                   # logement de la plaque de l'arretoir, jusqu'a la limite beige
def fen(u, *q): u = np.asarray(u, float); return np.maximum.reduce([np.interp(u, FENTES[k], (0, 1, 1, 0)) for k in q])
leve = lambda u: lis(np.interp(u, (.24, .340, .432, .56), (0, 1, 1, 0))) * .37 + lis(np.interp(u, (.60, .682, .776, .86), (0, 1, 1, 0))) * .14 + lis(np.interp(u, (2.16, 2.31, 2.53, 2.70), (0, 1, 1, 0))) * .34      # la garniture s'epaissit au-dessus des gaches et des penes, en pouces
AV_ = dict(e=-.36, d=-2.76)      # bord avant de la porte a la limite clair / beige : rempli par _haut_beige
avant = lambda u: pch(np.where(np.asarray(u, float) < 3.5, np.asarray(u, float) + 7, u), [(3.5, 0), (6.0, 1), (UAV, 1), (UAV + .11, .78), (6.95, .42), (7.1, .14), (7.24, 0), (10.6, 0)])
def prof_ch(u):
    """profil du chant clair de la porte : six rangs (e, d), de l'arete vue du poste vers la peau"""
    o, L, g, p = obl(u), leve(u), fen(u, "AV", "HAUT"), np.interp(u, (PLAQ[0], PLAQ[1]), (0, 1)); r = fen(u, "AR"); un = np.ones(len(u))
    E = [-.36 * un - .62 * o, -.15 - .64 * o, -.085 - .64 * o, -.07 - .60 * o, -.06 - .25 * o, -.06 - .10 * o]; D = [-(2.76 + L), -(2.64 + L), -(2.35 + L), -1.90 * un, -1.25 * un, -.95 * un]
    f = lambda A, B_, w: A * (1 - w) + B_ * w
    for w, ee, dd in ((g, (-.52, -.52, -.52, -.52), (-2.60 - L, -1.9, -1.25, -.66)), (r, (-1.02, -1.02, None, None), (-2.62 - L, -2.05, -1.6, None)), (p, (-1.30, -1.22, -.86, -.62), (-2.28, -2.06, -1.25, -.64))):
        for i in range(4):
            if ee[i] is not None: E[2 + i] = f(E[2 + i], ee[i], w)
            if dd[i] is not None: D[2 + i] = f(D[2 + i], dd[i], w)
    A = np.where(np.asarray(u) > 5, 1, 0) * 0 + avant(u); de_, dd_ = AV_['e'] + .36, AV_['d'] + 2.76
    for i, (k, kd) in enumerate(((1, 1), (.98, .97), (.80, .62), (.45, .10))): E[i] = E[i] + de_ * k * A; D[i] = D[i] + dd_ * kd * A
    return list(zip(E, D))
def chant(u, k): e, d = prof_ch(u)[k]; return bord_chant(u, e, d)
A_P = np.array([-144.62, -142.6, -140.2, -137.6, -135.2, -133.0, -131.2, -129.6, -128.2, -126.9, -125.6, -124.2, -122.6, -120.9, -119.8, -118.6, -117.35, -116.55])
def _coin(y, arriere=True):
    """point du contour de la porte a la hauteur y, sur le bord arriere ou avant"""
    P = peau(B_PP.D[:, 0], B_PP.D[:, 1], 0); k = np.nonzero(P[:, 2] < -130 if arriere else P[:, 2] > -121)[0]; i = k[np.abs(P[k, 1] - y).argmin()]; return B_PP.D[i]
UAR, UAV = (lambda f: (f(10.65, True), f(7.17, False)))(lambda y, r: (lambda u, q: float(u[np.linalg.norm(q - _coin(y, r), axis=1).argmin()]))(*(lambda u: (u, B_PP(u, 0)))(np.linspace(2, 7, 40001))))      # la limite clair / beige coupe le bord de la porte ici
def _haut_beige():
    """points communs au bas de la partie claire et au haut de la partie beige"""
    a = A_P.copy(); yl = pch(a, Y_LIMP); P = np.stack([x_peau(yl, a, 1, pch(a, D_LIMP)), yl, a], 1); P[0] = chant(np.array([UAR]), 0)[0]; global UAV; q = sad(P[-1:])[0]; u = np.linspace(6, 7, 20001)[:-1]; r = np.linalg.norm(B_PP(u, 0) - q[:2], axis=1); i = int(r.argmin()); UAV = float(u[i]); AV_.update(e=-float(r[i]), d=float(q[2])); return P
class LigneChant(Ligne):
    """bord de la garniture le long du bord de la porte, exactement aux memes points que le chant"""
    def __init__(self, u0, u1): self.c = lambda t: chant(u0 + (u1 - u0) * np.asarray(t, float), 0)
HB = _haut_beige()
def levre_poly(B, E, r=.55, lisse=.22):
    """boucle parallele a B, avec un retrait par cote (E : (debut, fin) par arc, en pouces vers l'interieur) et de vrais coins : pas de pli quand le retrait change au coin"""
    m = len(B.i); L = []
    for k in range(m):
        d = ((B.i[(k + 1) % m] - B.i[k]) * B.sens) % B.n; t = np.linspace(.16, .84, 40); j = (B.i[k] + B.sens * np.round(t * d).astype(int)) % B.n; e = E[k][0] + (E[k][1] - E[k][0]) * t; L.append(B.D[j] - e[:, None] * B.W[j])
    def inter(P, Q): u, v = P[-1] - P[-6], Q[0] - Q[5]; M = np.stack([u, -v], 1); x = np.linalg.solve(M, Q[0] - P[-1]); return P[-1] + u * x[0]
    C = [inter(L[k - 1], L[k]) for k in range(m)]; O = []
    for k in range(m):
        q, a_, b_ = C[k], unit(L[k - 1][-1] - C[k]), unit(L[k][0] - C[k]); t = np.linspace(0, 1, 9)[:, None]; O.append((q + a_ * r) * (1 - t) ** 2 + 2 * q * t * (1 - t) + (q + b_ * r) * t ** 2); O.append(L[k][(np.linalg.norm(L[k] - C[k], axis=1) > r * 1.2) & (np.linalg.norm(L[k] - C[(k + 1) % m], axis=1) > r * 1.2)])
    return Boucle(np.concatenate(O), C, lisse)
BLP = levre_poly(BVP, [(.56, .37), (.36, .42), (1.45, 1.45), (.30, .30), (.74, .78)])
S_VP = np.unique(np.round(np.r_[arcs([10, 5])[:-1], 1.70, 1.90], 9)); F_VP = np.array([0, .07, 1 / 7, .214, 2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, .93])      # stations du tour de vitre, plus serrees dans les coins
def cadre_clair():
    un = lambda U: np.ones(len(U)); eg = lambda U: -table_u(BVP.frac(U), [(0, .60), (.25, .39), (.9, .37), (1.2, .36), (1.8, .40), (2.12, 1.45), (2.88, 1.45), (3.15, .30), (3.9, .30), (4.1, .72), (4.8, .78), (5, .60)]); pg = lambda U: table_u(BVP.frac(U), [(0, .78), (.3, .68), (1.7, .72), (2.0, .92), (2.25, 1.16), (2.8, 1.16), (3.0, .92), (3.2, .70), (3.9, .70), (4.2, .85), (5, .78)])
    uar, uav = UAR, UAV; ud = lambda U: np.where(U < 2, U, np.where(U < 3, 2 + (uar - 2) * (U - 2), np.where(U < 4, uar, uav + (7 - uav) * (U - 4)))); lv = lambda U: np.where((U >= 3) & (U < 4), 0, leve(ud(U)))
    pr = lambda U: [(-.05 * un(U), -.43 * un(U)), (-.18 * un(U), -.48 * un(U)), (BLP(U, 0), -pg(U)), (BLP(U, .05), -pg(U) - .20), (.30 * un(U), -1.95 - .3 * lv(U)), (.66 * un(U), -2.52 - .85 * lv(U)), (1.02 * un(U), -2.76 - lv(U))]
    lim2 = Ligne(HB, droit=False)
    R = Tour([LigneChant(0, 1), LigneChant(1, 2), LigneChant(2, uar), lim2, LigneChant(uav, 7)]); pl = np.r_[FENTES["AV"], FENTES["HAUT"]]; pr2 = 2 + (np.r_[FENTES["AR"], PLAQ] - 2) / (uar - 2); U = np.unique(np.round(np.r_[S_VP, 2 + F_VP, pl, pr2, 3 + lim2.c.t, 4 + np.arange(1, 7) / 6], 9)); v = (0, 15, -128)
    anneau("POR_013", "vp_joint", BVP, R, pr, 2, U, [0, 1], "joint", vers=v); N = anneau("POR_013", "vp", BVP, R, pr, 2, U, serre([1, 2, 3, 4, 5, 6, 7, 8], (2, 2, 3, 1, 1, 4, 2)), "creme", dv=(2, 3), vers=v)
    # chant de la partie claire : memes stations
    Uc = np.unique(np.round(np.r_[uav + (7 - uav) * np.arange(6) / 6, 7 + S_VP, 7 + pl, 9 + (uar - 2) * np.r_[F_VP, 1], 9 + (pr2 - 2) * (uar - 2)], 9)); f = lambda U_, V_: Grille(np.stack([chant(np.where(np.asarray(U_) >= 7, np.asarray(U_) - 7, U_), k) for k in range(6)], 1), cv=(2, 3)).grille(np.arange(len(U_)), V_); n = Nappe("POR_013", "chant_clair", f, Uc, serre(np.arange(6), (1, 2, 2, 2, 2)), lambda u, v: np.where((v > 2) & (fen(np.where(u >= 7, u - 7, u), "AV", "HAUT", "AR") > .3), "noir_mat", "creme"), vers=None); oriente(n, lambda P, c=np.array([22, 12, -130.]): P - c)
    return lim2, uar, uav
import noyau; parois_N = noyau.NAPPES
def oriente(n, vers):
    """tourne la nappe pour que ses faces regardent dans la direction vers(P)"""
    P = n.P; g = np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]); n.ret = float((g * vers(P[:-1, :-1])).sum()) < 0; return n
HB_AV = []
def flanc_porte():
    a = A_P; yl = pch(a, Y_LIMP); yc, yb, xc, xr = (pch(a, T_) for T_ in (YT, YB, XCP, XRP)); x0 = x_peau(yl, a, 1, pch(a, D_LIMP)); b = np.clip((xr - xc) / 2.4, 0, 1)
    R = [(x0, yl), (x0 - .01, yl - .30), (x0 + (xr - x0) * .3, yl - .62), (x0 + (xr - x0) * .9, yl - 1.0), (xr, yl - 1.45)]; ym = np.minimum(yc + .95, yl - 1.9)
    R += [(xr, (yl - 1.45 + ym) / 2), (xr, ym), (xr - .10 * b, yc + .58), (xr - .50 * b - .02, yc + .33 * b + .26 * (1 - b)), ((xr + xc) / 2, yc + .20 * b + .12 * (1 - b)), (xc + .42, yc + .10), (xc + .16, yc), (xc + .02, yc - .24), (xc, yc - .62), (xc + .03, yb + .55), (xc + .16, yb + .18), (xc + .45, yb), (xc + .9, yb + .02), (np.full(len(a), 23.55), yb + .10)]
    G = np.stack([np.stack([np.broadcast_to(x, a.shape), np.broadcast_to(y, a.shape), a], 1) for x, y in R], 1)
    n = len(a); cible = a_ar(G[..., 1]) + .40 + .62 * np.interp(G[..., 1], [-3.86, 6.5, 12.09], [0, 0, .75]); w = lis((-134 - a) / (-134 - a[0]))[:, None]; G[..., 2] = G[..., 2] + w * (cible - a[0]); G[0, 0] = HB[0]; G[1:-1, 0] = HB[1:-1]      # le bord arriere suit l'oblique de l'ouverture
    k = n - 1; G[k, :, 2] = a_av(G[k, :, 1]) - 1.75; HB_AV[:] = [G[k, 0].copy()]; G[k, 0] = HB[-1]
    v = (0, 6, -128); i0, i1 = 12, 17; N = grille("POR_013", "flanc_p", G, "beige", vers=v, trous=[(i0, i1, 2, 9)])
    bague_ronde("POR_013", "flanc_p_bouche", N, (i0, i1, 2, 9), repere((22.40, 5.37, -118.53), (-.47, .38, -.795), (-.861, 0, .509)), (1.36, 1.36), "beige", 5, [(-.06, -.12)])
    return N
YLEV = [(-142, 2.0), (-139.95, 1.6), (-139.6, .5), (-139.0, -.6), (-138.2, -1.71), (-137, -2.5), (-135.7, -2.73), (-134.9, -2.73), (-133.9, -2.3), (-132.5, -.92), (-131.5, -.52), (-127.25, -.49), (-126.95, -.30), (-126.80, .25), (-126.70, .98), (-126.5, 1.0)]      # levre du vide-poche
def bas_porte():
    """vide-poche derriere, logement du marchepied replie devant, bas de porte"""
    a = np.array([-140.6, -140.0, -139.75, -139.5, -139.2, -138.85, -138.45, -138.0, -137.5, -136.9, -136.2, -135.5, -134.85, -134.3, -133.75, -133.2, -132.65, -132.0, -131.2, -130.0, -128.5, -127.25, -126.95, -126.80, -126.7]); yb, yl = pch(a, YB), pch(a, YLEV); xi = np.full(len(a), 21.62); ybas = np.interp(a, [-140.77, -126.97], [-3.86, -11.1]) + 1.15; ybas = np.minimum(ybas, yl - .5); yf = np.maximum(ybas + .2, np.minimum(-4.2, yl - 1.2)); yf = np.maximum(yf, np.interp(a, [-138.4, -137.6], [-1.45, -4.2])); yf = np.minimum(yf, yl - .55); xp = pch(a, XCP) + .28
    R = [(np.full(len(a), 23.55), yb + .10), (np.full(len(a), 23.9), np.minimum(yb - .4, yl + .4)), (np.full(len(a), 23.9), yl - .5), (np.full(len(a), 23.85), yf + .1), (xp + .55, yf), (xp + .42, yl - .45), (xp + .36, yl - .10), (xp + .18, yl), (xp + .03, yl - .12), (xp, yl - .45), (xp - .02, (yl + ybas) / 2), (xp + .02, ybas + .45), (xp + .16, ybas + .12), (xp + .5, ybas)]
    G = np.stack([np.stack([x, y, a], 1) for x, y in R], 1); grille("POR_013", "vide_poche", G, "beige", vers=(0, 0, -133), cv=(1, 3, 4))
    V_ = noyau.NAPPES[-1].P; e = V_[-1]; grille("POR_013", "vide_poche_bout", np.stack([e[[3, 2, 1, 0]], e[[4, 5, 6, 8]]], 1), "beige", du=True, dv=True, vers=(0, 0, -1)); e0 = V_[0]; grille("POR_013", "vide_poche_bout_ar", np.stack([e0[[3, 2, 1, 0]], e0[[4, 5, 6, 8]]], 1), "beige", du=True, dv=True, vers=(0, 0, 1))
    # logement du marchepied : coque lisse, soudee a la face du vide-poche
    b = np.array([-126.7, -126.55, -126.2, -125.5, -122.5, -119.5, -117.9, -117.35, -117.1, -116.75]); x = np.array([0, 21.6, 22.55, 23.05, 23.2, 23.15, 22.9, 22.3, 21.5, 21.15]); yb2 = pch(b, YB); q = lis((b + 126.7) / 2.2); L = []; ref = e[[0, 8, 9, 10, 11, 12, 13]]; ybf = float(ref[-1, 1])
    for k, (dx, yy) in enumerate(((None, yb2 + .10), (.10, yb2 - .10), (0, yb2 - .45), (0, np.full(10, -4.5)), (0, np.full(10, ybf + .45)), (.05, np.full(10, ybf + .12)), (.3, np.full(10, ybf)))): X = np.maximum(x, 22.6) if dx is None else x + dx; Y = ref[k, 1] * (1 - q) + yy * q; X = X.copy(); X[0] = ref[k, 0]; Y[0] = ref[k, 1]; L.append(np.stack([X, Y, b], 1))
    grille("POR_013", "logement_marchepied", np.stack(L, 1), "beige", su=2, sv=2, vers=(0, -3, -121.5))
def chant_bas(uar, uav):
    d = {n.ile: n for n in noyau.NAPPES if n.noeud == "POR_013"}; F_, V_, L_ = d["flanc_p"].P, d["vide_poche"].P, d["logement_marchepied"].P; P = np.r_[F_[0, :15], V_[0, 9:13], V_[1:, 13], L_[1:, -1], L_[-1, -2:0:-1], F_[-1, 14::-1]]; u = np.linspace(uar, uav, 3001); q = B_PP(u, -.2); X = peau(q[:, 0], q[:, 1], -1.6); k = np.array([np.linalg.norm((X - p) * [.6, 1, 1], axis=1).argmin() for p in P], float); k[0], k[-1] = 0, len(u) - 1; k = np.maximum.accumulate(k); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = .8 * k + .2 * l / l[-1] * (len(u) - 1); g = np.interp(k, np.arange(len(u)), u); g = np.convolve(np.r_[[g[0]] * 2, g, [g[-1]] * 2], np.ones(5) / 5, "valid"); g[0], g[-1] = uar, uav
    es = pch(g, [(3.0, -.66), (3.5, -.66), (3.8, -.80), (4.0, -.95), (4.2, -.80), (4.47, -.72), (5, -.66), (5.5, -.62), (5.95, -.72), (6.1, -.88), (6.7, -.88)]); de = pch(g, [(3.0, -.66), (5.9, -.66), (6.08, -1.92), (6.7, -1.92)]); Pq = sad(P); q = B_PP(g, es); Q_ = np.c_[q, de]; w = np.minimum(np.abs(g - uar), np.abs(g - uav)); w = lis(w * 18 / 1.2)[:, None]; C_ = [P]
    for i, t in enumerate((.05, .28, .55, .80, 1.0)): X = Pq * (1 - t) + Q_ * t; X[:, 2] += (.10 if i == 0 else 0); e_, d_ = prof_ch(np.clip(g, uar, 99) if False else np.where(g < 4, uar, uav) * np.ones(len(g)))[i + 1]; Y = np.c_[B_PP(g, e_), d_]; Z = X * w + Y * (1 - w); C_.append(peau(*Z.T))
    N = grille("POR_013", "chant_beige", np.stack(C_, 1), "beige", du=True, vers=None); oriente(N, lambda Q: Q - np.array([22, 3.0, -130.])); return N
INTER = []
class TourCorde(Tour):
    """entre deux stations du voisin, les stations ajoutees restent sur la corde : pas de jour entre les deux nappes"""
    def __init__(self, L, inter): super().__init__(L); self.i = inter
    def __call__(self, U):
        U = np.asarray(U, float); Z = super().__call__(U).copy()
        for a, b in self.i:
            g = (U > a + 1e-9) & (U < b - 1e-9)
            if g.any(): E = super().__call__(np.array([a, b - 1e-12])); t = ((U[g] - a) / (b - a))[:, None]; Z[g] = E[0] * (1 - t) + E[1] * t
        return Z
_LV = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/levre_porte.npz")      # bord de l'habillage de la porte refaite (lit_porte.py, lecture seule chez eux)
Y_SOMBRE_AV = 2.6                                                                                                    # l'habillage du montant avant est clair au-dessus
class Levre:
    """bord interieur de l'habillage de la porte refaite, retrouve a partir de mon contour : la garniture passe dessous (rang 0 et 1), puis en sort (rang 2)"""
    def __init__(self):
        from scipy.spatial import cKDTree
        self.s = _LV['s']; self.P, self.H, w = _LV["P"], _LV["prof"], unit(_LV["w"]); self.n = len(self.P); self.t = cKDTree(np.r_[self.P, self.P[:1]]); self.w = w
        sp = sad(self.P); q = sad(self.P + .5 * w); self.c = sp[:, :2]; self.o = (q[:, :2] - sp[:, :2]) * 2      # contour et direction sortante dans ma carte (s, a)
    def place(self, X):
        """numero de place (reel) du point du contour le plus proche"""
        _, i = self.t.query(X); i = i % self.n; o = []
        for x, k in zip(X, i):
            m = (1e9, k)
            for j in (k - 1, k):
                A, B_ = self.P[j % self.n], self.P[(j + 1) % self.n]; d = B_ - A; t = float(np.clip((x - A) @ d / max(d @ d, 1e-12), 0, 1)); e = float(np.linalg.norm(x - A - t * d)); m = min(m, (e, j + t))
            o.append(m[1])
        return np.array(o)
    def e(self, X, rang): k = self.place(X); return np.interp(k % self.n, np.arange(self.n + 1), np.r_[self.H[:, rang, 0], self.H[0, rang, 0]])
    def __call__(self, X, rang, de=0.0, dd=0.0):
        """points (s, a, d) du rang de l'habillage, decales de (de, dd)"""
        k = self.place(X); i = np.floor(k).astype(int); f = (k - i)[:, None]; g = lambda A: A[i % self.n] * (1 - f) + A[(i + 1) % self.n] * f; h = g(self.H[:, rang]); e = h[:, :1] + np.reshape(de, (-1, 1)); q = g(self.c) + g(self.o) * e; return np.c_[q, h[:, 1] + dd]
    def coque(self, X, rang, sort):
        """points (s, a, d) poses sur la face cabine de l'habillage au rang donne (reel), sortis de sort (po) selon sa normale"""
        k = self.place(X); i = np.floor(k).astype(int); f = (k - i)[:, None]; g = lambda A: A[i % self.n] * (1 - f) + A[(i + 1) % self.n] * f; r = np.broadcast_to(np.asarray(rang, float), len(X)); H = lambda x: np.stack([g(self.H[:, j]) for j in range(12)], 1)[np.arange(len(X)), np.floor(x).astype(int)] * (1 - (x % 1))[:, None] + np.stack([g(self.H[:, j]) for j in range(12)], 1)[np.arange(len(X)), np.floor(x).astype(int) + 1] * (x % 1)[:, None]
        h = H(r); t = unit(H(r + .3) - H(r - .3)); n = np.stack([t[:, 1], -t[:, 0]], 1); p, q = h + n * np.reshape(sort, (-1, 1)), h + n * np.reshape(sort, (-1, 1)) + t; o = unit(g(self.o)); G = lambda z: np.c_[g(self.c) + g(self.o) * z[:, :1], z[:, 1]]; return G(p), unit(G(q) - G(p))
COUVRE = ((.13, .25), (1.00, 1.22)); RANG_ARETE, H_PAROI, S_ARETE = 6.0, .65, .19      # 14 h : la garniture finit par une arete moulee nette au rang 6 de l'habillage, puis une paroi de 13 mm vers la peau ; en deca, la bande claire en retrait est l'habillage() de la porte (POUR_LA_PORTE.md)
#                                                                 # photo du joueur, 25/12 : sur le montant avant et le haut, la garniture passe PAR-DESSUS l'habillage jusqu'a son arrondi (rang 5,2 : au-dela, il est echancre devant les gaches) ; une seule surface, plus de ligne ni de marche
LIM_AV, W0 = [], .55                                                                                                  # place de la limite clair / sombre devant ; largeur minimale de garniture entre l'habillage et le montant (po)
def montant_gauche(B, LEVRE):
    """le montant gauche reprend la surface arrondie du montant droit, en miroir. L'habillage de la porte refaite arrive par endroits jusqu'a la crete : la couture des deux nappes recule alors sur le montant pour laisser W0 de garniture visible.
    Rend la couture C(U) dans la carte et sa direction, vers le montant"""
    import conges; conges.droite(); pb, pm = conges.nap("COQ_PLAFOND", "pb"), conges.nap("COQ_PLAFOND", "pb_M"); g = lambda U, V: pb.f(U, V) * [-1, 1, 1]; Ug = np.linspace(0, 2, 101); Vg = np.linspace(5.1, 7, 58); X = peau(*B(Ug, 0).T, 0); T9 = LEVRE(X, 9); w = LEVRE(X, 9, 1.0) - T9; w = w[:, :2] / np.linalg.norm(w[:, :2], axis=1)[:, None]; G = g(Ug, Vg); v = np.full(101, 7.0)
    for i in range(101):
        e = (sad(G[i])[:, :2] - T9[i, :2]) @ w[i]; w0 = float(np.interp(Ug[i], (.16, .30, .92, 1.08), (W0, .95, .95, W0))); ok = np.nonzero(e >= w0)[0]
        if e[-1] < w0: v[i] = Vg[ok[-1]] if len(ok) else Vg[0]
    v = np.array([v[max(i - 4, 0):i + 5].min() for i in range(101)]); k = np.exp(-.5 * (np.arange(-9, 10) / 3.2) ** 2); k /= k.sum(); v = np.convolve(np.r_[np.full(9, v[0]), v, np.full(9, v[-1])], k, "valid"); v = 7 - (7 - v) * lis(Ug / .08) * lis((2 - Ug) / .15); vs = PchipInterpolator(Ug, v); print("couture du montant gauche : rang le plus bas", v.min().round(2), "a U", Ug[v.argmin()].round(2))
    def fm(U, V): U, V = np.asarray(U, float), np.asarray(V, float); c = np.where(U <= 2, vs(np.clip(U, 0, 2)), 7.0); o = np.empty((len(U), len(V), 3)); b = V <= 5; o[:, b] = g(U, V[b]); W_ = 5 + (V[~b][None] - 5) * (c[:, None] - 5) / 2; o[:, ~b] = conges.paires_f(g, U, W_) if len(U) else o[:, ~b]; return o
    pm.f = fm; pm.P = fm(pm.U, pm.V)
    def C(U): U = np.asarray(U, float); c = vs(np.clip(U, 0, 2)); q = conges.paires_f(g, U, np.stack([c - .02, c], 1)); a, b = sad(q[:, 0]), sad(q[:, 1]); return b, unit(b - a)
    return C
TENDU = dict(bas=(.12, .24), haut=(1.55, 1.995), bombe=(.065, .20), rf=.75, vj=3.7, xc=.55, lisse=1.3, pas=1.5, peau=.28, tient=(.45, 1.05, 3e-3))
def montant_tendu(E, P, T_=TENDU):
    """25/12, 15 h 30 : la face visible du montant gauche, refaite entre deux rails : l'arete (rang 2 de la garniture, inchangee) et la levre du pare-brise (V 5 de pb_M). Une section constante : face tendue, bombee de moins d'un millimetre, puis un conge regulier qui rejoint le tableau du pare-brise. Les deux nappes gardent leur couture, a xc de la face."""
    from scipy.interpolate import CubicSpline; fE, fP = E.f, P.f; ug = np.linspace(0, 2, 241); A0 = fE(ug, np.array([2.0]))[:, 0]; G = fP(ug, np.array([T_["vj"] - .15, T_["vj"], 5.0])); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 2], axis=0), axis=1))]
    def lg_(Q, sig):      # lisse une courbe selon la longueur (po), bouts prolonges en miroir
        S = np.arange(0, s_[-1], .05); Y = np.stack([np.interp(S, s_, Q[:, j]) for j in range(3)], 1); m = int(4 * sig / .05); g_ = np.exp(-.5 * (np.arange(-m, m + 1) * .05 / sig) ** 2); g_ /= g_.sum(); Z = np.r_[2 * Y[0] - Y[m:0:-1], Y, 2 * Y[-1] - Y[-2:-m - 2:-1]]; Y = np.stack([np.convolve(Z[:, j], g_, "valid") for j in range(3)], 1); return np.stack([np.interp(s_, S, Y[:, j]) for j in range(3)], 1)
    sg = T_["lisse"]; J0 = G[:, 1]; J, tj, Lv = lg_(J0, sg), unit(lg_(unit(G[:, 1] - G[:, 0]), sg)), lg_(G[:, 2], sg)
    # les deux rails avancent ensemble : l'abscisse de la levre est une fonction douce de celle de l'arete, sinon un pli part de chaque coin
    sA = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A0, axis=0), axis=1))]; Sg = np.arange(0, sA[-1], .05); y_ = np.interp(Sg, sA, s_); si = T_["pas"]; m_ = int(4 * si / .05); g_ = np.exp(-.5 * (np.arange(-m_, m_ + 1) * .05 / si) ** 2); g_ /= g_.sum(); y_ = np.convolve(np.r_[2 * y_[0] - y_[m_:0:-1], y_, 2 * y_[-1] - y_[-2:-m_ - 2:-1]], g_, "valid"); s2 = np.clip(np.interp(sA, Sg, y_), 0, s_[-1]); re_ = lambda Q: CubicSpline(s_, Q)(s2); J, tj, Lv = re_(J), unit(re_(tj)), re_(Lv); print("glissement de la levre (po)", np.abs(s2 - s_)[(ug > .2) & (ug < 1.2)].max().round(2)); print("levre du montant lissee : ecart maxi %.1f mm, tableau %.1f mm" % tuple(np.linalg.norm(a - b, axis=1)[(ug > .2) & (ug < .8)].max() * 25.4 for a, b in ((Lv, G[:, 2]), (J, J0)))); ce = np.array([0, 20, -132.0])
    l = np.linalg.norm(A0 - Lv, axis=1)[:, None]; d = (A0 - Lv) / l; n = np.cross(np.gradient(A0 + Lv, axis=0), d); n = unit(n * np.sign(((ce - Lv) * n).sum(1))[:, None]); n = unit(lg_(n, sg)); F1 = Lv + d * np.minimum(T_["rf"], .45 * l); M = (A0 + F1) / 2 + n * 2 * (T_["bombe"][0] + (T_["bombe"][1] - T_["bombe"][0]) * lis((ug - .70) / .28))[:, None]
    def lis_u(Q): return CubicSpline(ug, Q)
    I = [lis_u(q) for q in (A0, M, F1, Lv, J, tj, J - J0)]; w = lambda U: lis((U - T_["bas"][0]) / (T_["bas"][1] - T_["bas"][0])) * lis((T_["haut"][1] - U) / (T_["haut"][1] - T_["haut"][0]))
    def face(U, x): a, m, f = (q(U)[:, None] for q in I[:3]); x = np.asarray(x, float)[None, :, None]; return a * (1 - x) ** 2 + 2 * m * x * (1 - x) + f * x * x
    def conge_(U, t):      # t 0 au tableau du pare-brise, 1 a la face
        m, f, lv, j, tj_ = (q(U)[:, None] for q in I[1:6]); t = np.asarray(t, float)[None, :, None]; dl = np.linalg.norm(f - j, axis=2)[..., None]; c1 = j + tj_ * dl * .42; c2 = f + unit(f - m) * dl * .42; return j * (1 - t) ** 3 + 3 * c1 * t * (1 - t) ** 2 + 3 * c2 * t * t * (1 - t) + f * t ** 3
    vj_ = T_["vj"]
    def gE(U, V):
        U, V = np.asarray(U, float), np.asarray(V, float); X = fE(U, V).copy(); u = np.clip(U, 0, 2); k = np.where((U > 0) & (U < 2), w(u), 0)[:, None, None]; b = V > 2
        if b.any() and k.any(): X[:, b] = X[:, b] * (1 - k) + face(u, (V[b] - 2) / 5 * T_["xc"]) * k
        return X
    def gP(U, V):
        U, V = np.asarray(U, float), np.asarray(V, float); X = fP(U, V).copy(); u = np.clip(U, 0, 2); k = np.where((U > 0) & (U < 2), w(u), 0)[:, None, None]; vj, vf = T_["vj"], 5.5; b = (V > vj) & (V <= vf); c = V > vf; e = V <= vj
        if e.any() and k.any(): X[:, e] += I[6](u)[:, None] * np.clip((V[e] - 1) / (vj - 1), 0, 1)[None, :, None] ** 2 * k
        if b.any() and k.any(): X[:, b] = X[:, b] * (1 - k) + conge_(u, (V[b] - vj) / (vf - vj)) * k
        if c.any() and k.any(): X[:, c] = X[:, c] * (1 - k) + face(u, 1 - (V[c] - vf) / (7 - vf) * (1 - T_["xc"])) * k
        return X
    # du coin haut au plafond (U .92 a 2) : la peau la plus tendue entre la face, l'arete, le tableau du pare-brise et le plafond existant (flexion minimale), a la place des anciens plis
    import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.interpolate import RectBivariateSpline
    U0_ = T_["peau"]; ud = np.linspace(U0_, 2.0, 1201); XA, XL = fE(ud, np.array([2.0]))[:, 0], gP(ud, np.array([vj_, 5.0]))[:, 1]; td = np.r_[0, np.cumsum(.5 * np.linalg.norm(np.diff(XA, axis=0), axis=1) + .5 * np.linalg.norm(np.diff(XL, axis=0), axis=1))]; t_de = lambda U: np.interp(U, ud, td); tb_ = np.linspace(0, td[-1], 130); Ub = np.interp(tb_, td, ud); Ub[-1] = 2.0; cb = np.linspace(0, 12 - vj_, 56); ve, vp = 2 + cb[cb <= 5], 12 - cb[cb > 5]; Xb = np.concatenate([gE(Ub, ve), gP(Ub, vp)], 1); Xb[-1] = np.concatenate([fE(np.array([2 - 1e-9]), ve), fP(np.array([2 - 1e-9]), vp)], 1)[0]; Xb[-2] = np.concatenate([fE(Ub[-2:-1], ve), fP(Ub[-2:-1], vp)], 1)[0]
    m, q = Xb.shape[:2]; id_ = np.arange(m * q).reshape(m, q); F_ = Xb.reshape(-1, 3); ar_ = np.r_[np.stack([id_[1:].ravel(), id_[:-1].ravel()], 1), np.stack([id_[:, 1:].ravel(), id_[:, :-1].ravel()], 1)]; le = np.maximum(np.linalg.norm(F_[ar_[:, 0]] - F_[ar_[:, 1]], axis=1), 1e-3); W_ = sp.coo_matrix((np.r_[1 / le, 1 / le], (np.r_[ar_[:, 0], ar_[:, 1]], np.r_[ar_[:, 1], ar_[:, 0]])), shape=(m * q, m * q)).tocsr(); de = np.asarray(W_.sum(1)).ravel(); mo = np.asarray((sp.coo_matrix((np.r_[le, le], (np.r_[ar_[:, 0], ar_[:, 1]], np.r_[ar_[:, 1], ar_[:, 0]])), shape=(m * q, m * q))).sum(1)).ravel() / np.maximum(np.asarray((W_ > 0).sum(1)).ravel(), 1)
    La = sp.diags(1 / mo) @ (sp.identity(m * q) - sp.diags(1 / de) @ W_); K_ = (La.T @ La).tocsr(); fx = np.zeros((m, q), bool); fx[:3] = fx[-2:] = True; fx[:, :1] = fx[:, -2:] = True; fx = fx.ravel(); li = ~fx; Y_ = F_.copy()
    # la peau reste a 1,5 mm au moins de l'habillage de la porte qu'elle couvre
    from scipy.spatial import cKDTree; LV_ = Levre(); uh = np.linspace(.75, 1.99, 160); Xh = peau(*B_PP(uh, 0).T, 0); Hq = [(LV_.coque(Xh, r_, 0)[0], LV_.coque(Xh, r_, .1)[0]) for r_ in np.arange(6.0, 10.01, .25)]; H0 = np.concatenate([peau(*q0.T) for q0, _ in Hq]); Hn = unit(np.concatenate([peau(*q1.T) for _, q1 in Hq]) - H0); kd = cKDTree(H0); jeu_ = .06; pen = np.zeros(m * q); but = np.zeros((m * q, 3)); dg_ = float(np.median(K_.diagonal())); a0_, a1_, am_ = T_["tient"]; att = dg_ * am_ * np.repeat((1 - lis((Ub - a0_) / (a1_ - a0_))) ** 3, q)      # le montant garde sa face presque plate, puis se libere peu a peu vers le plafond
    for tour_ in range(7):
        Kp = K_ + sp.diags(pen + att); Y_[li] = np.stack([spsolve(Kp[li][:, li].tocsc(), pen[li] * but[li, j] + att[li] * F_[li, j] - (K_[li][:, fx] @ F_[fx, j])) for j in range(3)], 1); di, ih = kd.query(Y_); hh = ((Y_ - H0[ih]) * Hn[ih]).sum(1); la = np.linalg.norm(Y_ - H0[ih] - hh[:, None] * Hn[ih], axis=1); ba = li & (la < .06) & (hh > -.6) & (hh < jeu_ - .004)
        if not ba.any(): break
        but[ba] = Y_[ba] + Hn[ih[ba]] * (jeu_ - hh[ba])[:, None]; pen[ba] = dg_ * 3
    print("tours", tour_ + 1, "points encore trop pres", int(ba.sum()), "pire %.2f mm" % (hh[li & (la < .06) & (hh > -.6)].min() * 25.4)); De = (Y_ - F_).reshape(m, q, 3); Sp = [RectBivariateSpline(tb_, cb, Y_.reshape(m, q, 3)[:, :, j]) for j in range(3)]; print("peau tendue au plafond : ecart maxi %.1f mm" % (np.linalg.norm(De, axis=2).max() * 25.4))
    def pose(X, b, U, c):
        g_ = np.flatnonzero((U > U0_) & (U < 2)); j_ = np.flatnonzero(b)
        if len(g_) and len(j_): u = U[g_]; os_ = np.argsort(c, kind="stable"); cu, iv = np.unique(c, return_inverse=True); tu, it = np.unique(t_de(u), return_inverse=True); Z = np.stack([z(tu, cu) for z in Sp], 2)[it][:, iv]; k = lis((u - U0_) / .10)[:, None, None]; X[np.ix_(g_, j_)] = X[np.ix_(g_, j_)] * (1 - k) + Z * k
        return X
    def hE(U, V): U, V = np.asarray(U, float), np.asarray(V, float); b = V > 2; return pose(gE(U, V), b, U, V[b] - 2)
    def hP(U, V): U, V = np.asarray(U, float), np.asarray(V, float); b = V > vj_; return pose(gP(U, V), b, U, 12 - V[b])
    E.f, P.f = hE, hP; E.P, P.P = hE(E.U, E.V), hP(P.U, P.V)
def paroi_gauche():
    """entourage fixe de la porte pilote : la garniture sort de dessous le bord de l'habillage (refonte/porte_pilote) et rejoint les memes lignes que le cote droit, en miroir"""
    LM, LP, LC, LA = L_MONT.mir(), L_PLI.mir(), L_COTE.mir(), L_ARR.mir(); yv = np.array([10.35, 8, 5.5, 3, 0, -3, -6.5, -10, -13, Y_PL]); xv = np.array([float(LA(np.array([1.]))[0, 0]), 23.55, 23.1, 22.6, 22.2, 21.95, 21.8, 21.7, 21.45, 21.3]); LB = Ligne(np.stack([xv, yv, np.full(10, A_AR)], 1))
    sol1 = Ligne([(21.3, Y_PL, A_AR), (21.0, Y_PL, -140), (20.6, Y_PL, -127.2)]); sol2 = Ligne([(20.6, Y_PL, -127.2), (20.6, Y_PL, -121), (float(pch(Y_PL, XP)), Y_PL, float(A_PG(Y_PL)))]); yy = np.array([4.6, 2.6, 1.3, -.4, -2.1, -3.4, -6.5, -9.5, -12.5, Y_PL])[::-1]; lg = L_AV(np.array([0.]))[0] * M_; av1 = Ligne([(float(pch(y, XP)), y, float(A_PG(y))) for y in yy] + [(22.62, 6.0, float(A_PG(6.0))), tuple(lg)]); av2 = L_AV.mir()
    ylar, ylav = 10.35, float(lg[1]); B = Boucle(contour("pilote"), [pt_sa(PP[0], 1), pt_sa(PP[1], 1), pt_sa((-136.0, 28.7), 1), pt_sa(PP[2], 1), _coin(ylar), pt_sa((-140.77, -3.86), 1), pt_sa((-126.97, -11.1), 1), pt_sa(PP[6], 1), _coin(ylav, False)], .30); LEVRE = Levre(); C_ = montant_gauche(B, LEVRE)
    gu = np.linspace(5.5, 6.98, 3001); S_W = np.interp([-127.26, -127.12, -117.80, -117.66], B(gu, 0)[:, 1], gu); T0_ = Tour([LM, LP, LC, LA, LB, sol1, sol2, av1, av2])
    def R(U):
        U = np.asarray(U, float); r = T0_(U).copy(); m = (U > 1e-9) & (U < 2 - 1e-9); r[m] = C_(U[m])[0] if m.any() else r[m]; m = (U > 8 + 1e-9) & (U < 9 - 1e-9)
        if m.any():      # derriere la joue de la casquette, l'habillage couvre la planche jusqu'a son fond noir : la garniture depasse d'au moins 3 mm
            X = peau(*B(U[m], 0).T, 0); t = LEVRE(X, 9); w = LEVRE(X, 9, 1.0) - t; w[:, 2] = 0; w = unit(w); e = ((r[m] - t) * w).sum(1); f = np.log1p(np.exp((e - .14) / .05)) * .05 + .14; f = np.where(e > .5, e, f); q = r[m] + w * (f - e)[:, None]; h = lis((.30 - e) / .30)[:, None]; q[:, 2:] = q[:, 2:] * (1 - h) + (t[:, 2:] + .06) * h; r[m] = q
        return r
    TK = (.07, .20, .40, .68)
    def pr(U):
        U = np.asarray(U, float); X = peau(*B(U, 0).T, 0); r = R(U); T1 = LEVRE(X, 10, .0, .022); k10, k11 = LEVRE.e(X, 10), LEVRE.e(X, 11); T0 = LEVRE(X, 10, -.05 - .17 * lis((k10 - k11 - .10) / .20), .05); T2 = LEVRE(X, 9, .045, .06); w = unit(LEVRE(X, 9, 1.0) - LEVRE(X, 9)); ch = r - T2; l = np.linalg.norm(ch, axis=1)[:, None]; c = unit(ch); k = np.where((U >= 0) & (U <= 2), np.maximum(1 - lis(U / .15), lis((U - 1.6) / .4)), 1.0)[:, None]; m = (U > 1e-9) & (U < 2 - 1e-9); t = c.copy()
        if m.any(): t[m] = -C_(U[m])[1]      # la garniture arrive dans le prolongement du montant
        d0, d1 = unit(w * (1 - k) + c * k), unit(-t * -1 * (1 - k) + c * k); A, D = T2 + d0 * l / 3, r - d1 * l / 3; L = [T0, T1, T2] + [T2 * (1 - q) ** 3 + 3 * A * q * (1 - q) ** 2 + 3 * D * q * q * (1 - q) + r * q ** 3 for q in TK]
        kc = lis((U - COUVRE[0][0]) / (COUVRE[0][1] - COUVRE[0][0])) * lis((COUVRE[1][1] - U) / (COUVRE[1][1] - COUVRE[1][0])); m = kc > 1e-6
        if m.any():
            Xm = X[m]; rg = 8.20 - (8.20 - RANG_ARETE) * kc[m]; sa = .065 + (S_ARETE - .065) * kc[m]; ar, _ = LEVRE.coque(Xm, rg, sa); c0, c1 = ar + [0, 0, H_PAROI], ar + [0, 0, .045]; c2, _ = LEVRE.coque(Xm, rg + .16, sa); bo = lis((U[m] - .74) / .06) * lis((.98 - U[m]) / .06); cl, _ = LEVRE.coque(Xm, 8.0, .07 + .08 * bo); tl = LEVRE.coque(Xm, 7.3, .05)[1]; rm, fin_ = r[m], -unit(C_(U[m])[1])      # fin_ : direction du montant a la couture
            lg = lambda a, b: np.linalg.norm(b - a, axis=1)[:, None]; cd = unit(rm - cl); tl = unit(tl * .5 + cd); fin_ = unit(fin_ * .5 + cd * .5); hb_ = lambda a, ta, b, tb, q: a * (1 - q) ** 3 + 3 * (a + ta * lg(a, b) / 3) * q * (1 - q) ** 2 + 3 * (b - tb * lg(a, b) / 3) * q * q * (1 - q) + b * q ** 3
            Lc = [c0, c1, c2, LEVRE.coque(Xm, np.maximum(rg + .16 + (7.84 - rg) * .34, rg + .18), .075 + (sa - .065) * .62)[0], LEVRE.coque(Xm, np.maximum(rg + .16 + (7.84 - rg) * .67, rg + .20), .075 + (sa - .065) * .22)[0], cl, hb_(cl, tl, rm, fin_, .5) - np.c_[bo * 0, bo * 0, bo * .055]]; b = lis(kc[m] / .06)[:, None]
            for j in range(7): L[j][m] = L[j][m] * (1 - b) + Lc[j] * b
        g = np.interp(U, S_W, (0, 1, 1, 0))
        if g.max() > 0:      # sous le seuil de porte de l'exterieur (y -12,35) : la garniture s'arrete a 1,8 mm
            am = B(U, 0)[:, 1]
            for j, xk in enumerate((23.6, 23.2, 22.8, 22.45, 22.0, 21.5, 21.1)): q = sad(np.stack([np.full(len(U), xk), np.full(len(U), -12.42), am], 1)); L[j] = L[j] * (1 - g)[:, None] + q * g[:, None]
        return [(q[:, :2], q[:, 2]) for q in L]
    a3 = L_ARR.c.t[:-1]; U = np.unique(np.round(np.r_[S01, S_W, 2 + FC[:-1], 3 + a3, 4 + arcs([7, 5, 4])[:-1], 7 + av1.c.t, 8 + T_AV], 9)); v = (0, 12, -130); us = 7 + float(av1.de(Y_SOMBRE_AV, 1)); LIM_AV[:] = [us]
    V_ = serre(np.arange(8), (1, 1, 1, 2, 2, 3, 3)); N = anneau("COQ_PAROI_G", "entourage_porte", B, R, pr, 1, U, V_, lambda u, v: np.where((u > 4) & (u < us), "beige", "creme"), dv=(1, 2), vers=v); i0 = int(np.abs(U - 3).argmin()); coupe_masque("COQ_PAROI_G", "masque_g", N, (i0, i0 + 8, ix(V_, 3), ix(V_, 7)), 1); import conges; montant_tendu(N, conges.nap("COQ_PLAFOND", "pb_M")); return N
def tout(): paroi_gauche()      # la porte elle-meme (POR_010 a POR_013, GAU_034, DIV_001) est faite par refonte/porte_pilote
if __name__ == "__main__":
    import apercu as A; import haut, bas; haut.tout(); bas.tout(); n0 = len(noyau.NAPPES); tout(); N = noyau.NAPPES; print(sum(n.tris for n in N), boite(N)); A.vues(N, ["photoD", "gauche"], "images/v4_"); A.vues([n for n in N if n.noeud == "POR_013"], ["porte"], "images/v4_seule_")
