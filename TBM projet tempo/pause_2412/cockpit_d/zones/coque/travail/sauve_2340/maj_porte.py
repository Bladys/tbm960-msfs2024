# -*- coding: utf-8 -*-
import re
p = "porte.py"; s = open(p, encoding="utf-8").read()
# 1. outils : places le long du contour, obliquite du bord arriere, logements des gaches et de la plaque
a = s.index("def bord_chant(U, e, d)"); b = s.index("A_P = np.array(")
s = s[:a] + '''def bord_chant(U, e, d): q = B_PP(U, e); return peau(q[:, 0], q[:, 1], d)
# ---- places le long du contour de la porte (parametre u de B_PP, le meme pour toutes les boucles posees sur ce contour)
_ug = np.linspace(0, 7, 7001); _xg0 = float(B_PP.idx(np.array([0.]))[0]); _yg = np.maximum.accumulate((B_PP.idx(_ug) - _xg0) * B_PP.sens)
def upp(B, U): return np.interp(((B.idx(np.asarray(U, float)) - _xg0) * B_PP.sens) % B_PP.n, _yg, _ug)
def u_de(B, k, up): g = k + np.linspace(1e-6, .99999, 4001); return np.interp(up, upp(B, g), g)      # stations de l'arc k qui tombent aux places up
obl = lambda u: pch(u, [(2.2, 0), (2.42, 1), (2.75, 1), (2.92, .8), (3.1, .62), (3.35, 0)])            # le bord arriere de l'embrasure est oblique (tole PP_CADRE)
FENTES = {"AV": (.340, .3465, .4185, .432), "HAUT": (.682, .6885, .7605, .776), "AR": (2.383, 2.390, 2.500, 2.507)}      # logements des gaches : fin, plein, plein, fin
PLAQ = (2.862, 2.868)                                                                                                   # logement de la plaque de l'arretoir, jusqu'a la limite beige
def fen(u, *q): u = np.asarray(u, float); return np.maximum.reduce([np.interp(u, FENTES[k], (0, 1, 1, 0)) for k in q])
leve = lambda u: np.maximum.reduce([lis(np.interp(u, (.27, .340, .432, .52), (0, 1, 1, 0))), lis(np.interp(u, (.60, .682, .776, .85), (0, 1, 1, 0))), lis(np.interp(u, (2.16, 2.31, 2.53, 2.70), (0, 1, 1, 0)))])      # la garniture s'epaissit de 12 mm au-dessus des gaches et des penes
def prof_ch(u):
    """profil du chant clair de la porte : six rangs (e, d), de l'arete vue du poste vers la peau"""
    o, L, g, p = obl(u), leve(u), fen(u, "AV", "HAUT"), np.interp(u, (PLAQ[0], PLAQ[1]), (0, 1)); r = fen(u, "AR"); un = np.ones(len(u))
    E = [-.36 * un - .62 * o, -.15 - .64 * o, -.085 - .64 * o, -.07 - .60 * o, -.06 - .25 * o, -.06 - .10 * o]; D = [-(2.76 + .49 * L), -(2.64 + .49 * L), -(2.35 + .55 * L), -1.90 * un, -1.25 * un, -.95 * un]
    f = lambda A, B_, w: A * (1 - w) + B_ * w
    for w, ee, dd in ((g, (-.56, -.56, -.56, -.56), (-3.07, -1.9, -1.25, -.66)), (r, (-1.02, -1.02, None, None), (-3.10, -2.05, -1.6, None)), (p, (-1.30, -1.22, -.86, -.62), (-2.28, -2.06, -1.25, -.64))):
        for i in range(4):
            if ee[i] is not None: E[2 + i] = f(E[2 + i], ee[i], w)
            if dd[i] is not None: D[2 + i] = f(D[2 + i], dd[i], w)
    return list(zip(E, D))
def chant(u, k): e, d = prof_ch(u)[k]; return bord_chant(u, e, d)
''' + s[b:]
s = s.replace("P[0] = bord_chant(np.array([UAR]), *CH[0])[0]; return P", "P[0] = chant(np.array([UAR]), 0)[0]; return P")
s = s.replace('''class LigneChant(Ligne):
    """bord de la garniture le long du bord de la porte, avec les memes stations que le chant"""
    pass''', '''class LigneChant(Ligne):
    """bord de la garniture le long du bord de la porte, exactement aux memes points que le chant"""
    def __init__(self, u0, u1): self.c = lambda t: chant(u0 + (u1 - u0) * np.asarray(t, float), 0)''')
# 2. partie claire
a = s.index("    pr = lambda U: [(-.05 * un(U), -.38 * un(U))"); b = s.index("    return lim2, uar, uav")
s = s[:a] + '''    uar, uav = UAR, UAV; ud = lambda U: np.where(U < 2, U, np.where(U < 3, 2 + (uar - 2) * (U - 2), np.where(U < 4, uar, uav + (7 - uav) * (U - 4)))); lv = lambda U: np.where((U >= 3) & (U < 4), 0, leve(ud(U)))
    pr = lambda U: [(-.05 * un(U), -.38 * un(U)), (-.18 * un(U), -.44 * un(U)), (eg(U), -pg(U)), (eg(U) + .05, -pg(U) - .20), (.30 * un(U), -1.95 - .12 * lv(U)), (.66 * un(U), -2.52 - .38 * lv(U)), (1.02 * un(U), -2.76 - .47 * lv(U))]
    fin_ = chant(np.array([uav]), 0); lim2 = Ligne(np.r_[HB, fin_], droit=False)
    R = Tour([LigneChant(0, 1), LigneChant(1, 2), LigneChant(2, uar), lim2, LigneChant(uav, 7)]); pl = np.r_[FENTES["AV"], FENTES["HAUT"]]; pr2 = 2 + (np.r_[FENTES["AR"], PLAQ] - 2) / (uar - 2); U = np.unique(np.round(np.r_[arcs([10, 5, 7])[:-1], pl, pr2, 3 + lim2.c.t, 4 + np.arange(1, 4) / 3], 9)); v = (0, 15, -128)
    anneau("POR_013", "vp_joint", BVP, R, pr, 2, U, [0, 1], "joint", vers=v); N = anneau("POR_013", "vp", BVP, R, pr, 2, U, [1, 2, 3, 4, 5, 6, 7, 8], "creme", dv=(2, 3), vers=v)
    # chant de la partie claire : memes stations
    Uc = np.unique(np.round(np.r_[uav + (7 - uav) * np.arange(3) / 3, 7 + arcs([10, 5])[:-1], 7 + pl, 9 + (uar - 2) * np.arange(8) / 7, 9 + (pr2 - 2) * (uar - 2)], 9)); f = lambda U_, V_: Grille(np.stack([chant(np.where(np.asarray(U_) >= 7, np.asarray(U_) - 7, U_), k) for k in range(6)], 1), cv=(2, 3)).grille(np.arange(len(U_)), V_); n = Nappe("POR_013", "chant_clair", f, Uc, np.arange(6), "creme", vers=None); oriente(n, lambda P, c=np.array([22, 12, -130.]): P - c)
''' + s[b:]
# 3. bord arriere beige : il suit l'oblique
s = s.replace("cible = a_ar(G[..., 1]) + .40;", "cible = a_ar(G[..., 1]) + .40 + .62 * np.interp(G[..., 1], [-3.86, 6.5, 12.09], [0, 0, .75]);")
# 4. chant beige : face reglee du bord vers la tole de la porte
a = s.index("k = .8 * k + .2 * l / l[-1] * (len(u) - 1);"); b = s.index("def paroi_gauche():")
s = s[:a] + '''k = .8 * k + .2 * l / l[-1] * (len(u) - 1); g = np.interp(k, np.arange(len(u)), u); g = np.convolve(np.r_[[g[0]] * 2, g, [g[-1]] * 2], np.ones(5) / 5, "valid"); g[0], g[-1] = uar, uav
    es = pch(g, [(3.0, -.66), (3.5, -.66), (3.8, -.80), (4.0, -.95), (4.2, -.80), (4.47, -.72), (5, -.66), (5.5, -.62), (5.95, -.72), (6.1, -.88), (6.7, -.88)]); de = pch(g, [(3.0, -.66), (5.9, -.66), (6.08, -1.92), (6.7, -1.92)]); Pq = sad(P); q = B_PP(g, es); Q_ = np.c_[q, de]; w = np.minimum(np.abs(g - uar), np.abs(g - uav)); w = lis(w * 18 / 1.2)[:, None]; C_ = [P]
    for i, t in enumerate((.05, .28, .55, .80, 1.0)): X = Pq * (1 - t) + Q_ * t; X[:, 2] += (.10 if i == 0 else 0); e_, d_ = prof_ch(np.clip(g, uar, 99) if False else np.where(g < 4, uar, uav) * np.ones(len(g)))[i + 1]; Y = np.c_[B_PP(g, e_), d_]; Z = X * w + Y * (1 - w); C_.append(peau(*Z.T))
    N = grille("POR_013", "chant_beige", np.stack(C_, 1), "beige", du=True, vers=None); oriente(N, lambda Q: np.array([10, 0, -130.]) - Q); return N
class TourCorde(Tour):
    """entre deux stations du voisin, les stations ajoutees restent sur la corde : pas de jour entre les deux nappes"""
    def __init__(self, L, inter): super().__init__(L); self.i = inter
    def __call__(self, U):
        U = np.asarray(U, float); Z = super().__call__(U).copy()
        for a, b in self.i:
            g = (U > a + 1e-9) & (U < b - 1e-9)
            if g.any(): E = super().__call__(np.array([a, b - 1e-12])); t = ((U[g] - a) / (b - a))[:, None]; Z[g] = E[0] * (1 - t) + E[1] * t
        return Z
''' + s[b:]
# 5. entourage fixe
a = s.index("; pr = lambda U: [(-.05 * un(U), -.90 * un(U)), (-.06"); b = s.index("def tout(): r = cadre_clair()")
s = s[:a] + '''
    def pr(U):
        u = upp(B, U); o = obl(u); L = np.where(u < 2, leve(u), 0); g = fen(u, "AV", "HAUT"); m = lambda x, y: x * (1 - g) + y * g; dd = d_(U)
        return [(m(-.02 - .10 * o, .26), -.90 * un(U)), (m(-.03 - .56 * o, .27), -1.70 - .25 * o), (m(.05 - .66 * o, .30), -np.maximum(2.25 * dd, 2.05 * o) - .72 * L), (m(.28 - .66 * o, .40), -2.55 * dd - .56 * L), (.66 - .5 * o, -2.70 * dd - .46 * L)]
    ba = arcs([10, 3])[:-1]; pl = np.r_[FENTES["AV"], FENTES["HAUT"]]; inter = [(ba[i], ba[i + 1]) for i in range(10) if ((pl > ba[i]) & (pl < ba[i + 1])).any()]; R = TourCorde([LM, LP, LC, LA, LB, sol1, sol2, av1, av2], inter); a3 = L_ARR.c.t[:-1]; U = np.unique(np.round(np.r_[ba, u_de(B, 0, pl), 2 + FC[:-1], 3 + a3, 4 + arcs([7, 5, 4])[:-1], 7 + av1.c.t, 8 + np.arange(1, 6) / 5], 9)); v = (0, 12, -130)
    N = anneau("COQ_PAROI_G", "entourage_porte", B, R, pr, 3, U, [0, 1, 2, 3, 4, 5, 6, 7], lambda u, v: np.where((u > 4) & (u < 8), "beige", "creme"), vers=v); i0 = int(np.abs(U - 3).argmin()); coupe_masque("COQ_PAROI_G", "masque_g", N, (i0, i0 + 8, 4, 7), 1)
    # joint noir au fond du jeu, tout autour de la porte fermee ; il s'arrete aux gaches
    Uj = np.unique(np.round(np.r_[U, u_de(B, 0, pl)], 9)); up_ = upp(B, Uj); 
    return N
''' + s[b:]
open(p, "w", encoding="utf-8").write(s)
