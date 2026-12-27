# -*- coding: utf-8 -*-
"""ecrans.py : GDU 1250W, structure de la planche et tole du bandeau, en mm dans les plans « ecran » et « bandeau ». H = 0 forme basse, 1 forme haute.
Cotes relevees sur les photos 01a, 01b, 01c redressees (LISEZMOI)."""
from outils2d import *

CX = 325.5                                             # entraxe des ecrans (12,815 pouces)
PAS_T = 21.717                                         # pas des touches (0,855 pouce)
XT = [(i - 6.5) * PAS_T for i in range(1, 13)]; YT = -94.3; LT, HT, JT = 13.5, 9.7, .3      # touches : axe, taille, jeu
W, HH = 160.7, 109.7                                   # demi-cadre
IMG = (261.0, 164.0, 3.65)                             # image allumee : largeur, hauteur, milieu v
Z_VITRE = -6.4; Z_FOND = -6.7
VIS_GDU = [(-137.2, 100.9), (139.4, 101.2), (-140.2, -101.3), (136.9, -101.3)]
CELL_GDU = [(-146.0, 91.9, 2.9), (142.9, -90.2, 2.95)]; R_COIN = 3.0      # rayon des coins bas de la fenetre : la cellule de droite s'y loge
SD = [(148.65, 32.6, 59.3), (148.65, -3.1, 24.3)]


def rampe(v): return 1.5 * doux((np.asarray(v, float) - 82) / 26)


def _demi_crete(H):
    """Bord du plateau, du coin haut gauche au milieu du bas."""
    a = 4.55 / math.sqrt(2); h = [(-155.7 - a, 104.7 + a), (-155.6, 103.0), (-152.8, 97.4), (-151.0, 90.4), (-150.2, 82.0)]
    if H: h = [tuple(q) for q in lisse(h, 5)]
    n = 12 if H else 4; return h + [(-150.2, y) for y in ((40, -10, -60) if not H else (40, -10, -60))] + [(-140.7 + 9.5 * math.cos(math.radians(180 + 90 * i / n)), -88.0 + 9.5 * math.sin(math.radians(180 + 90 * i / n))) for i in range(n + 1)]


def crete(H):
    g = _demi_crete(H); return np.array(g + [(-x, y) for x, y in reversed(g)])


_POLY = [None]


def z_plateau(H):
    """Hauteur de la face avant du cadre : plateau a 1,5 mm, marche de 1,1 mm, bord exterieur qui remonte vers les coins du haut."""
    C = crete(1); P = np.vstack([[(-190, 140)], C, [(190, 140)]]); f = (lambda t: 1 - doux(t)) if H else (lambda t: 1 - np.clip(t, 0, 1))

    def z(x, y):
        q = np.stack([np.asarray(x, float).ravel(), np.asarray(y, float).ravel()], 1); s = distance(q, [C]); s[dedans(q, [P])] = 0; r = rampe(q[:, 1]); s[s < .02] = 0; return r + (1.5 - r) * f(s / 1.1)
    return z


def arche(u): return 102.0 - 5.0 * (np.asarray(u, float) / 141.7) ** 2


def rainure(u):
    """Bord bas de l'incrustation GARMIN, releve sur 01c : 97,4 au milieu, 107,6 aux pointes."""
    u2 = np.asarray(u, float) ** 2; return 97.4 + .0055625 * u2 - 6.25e-7 * u2 * u2


def bosse(u):
    """Bord haut de la fenetre : arche, et levre de la languette GARMIN qui avance de 1,35 mm autour de l'incrustation, par-dessus le biseau."""
    u = np.asarray(u, float); a, b = arche(u), rainure(np.clip(u, -46, 46)) - 1.35 * np.sqrt(1 + (.011125 * u) ** 2); m = np.minimum(a, b); return m - np.log(np.exp(-2.2 * (a - m)) + np.exp(-2.2 * (b - m))) / 2.2


def fenetre(H, d):
    """Contour de la fenetre au niveau du plateau, agrandi de d. Rend (contour, indices du bord haut)."""
    k = 6 if H else 2; X = [-122, -96, -72, -54, -43, -37, -32, -27, -21, -14, -7, 0]; X = X + [-x for x in reversed(X[:-1])]
    if H: X = sorted(set(X) | set(np.arange(-46, 46.1, 2.0).tolist()))
    r = 1.6 + d; x0 = 141.7 + d; y0 = -87.9 - d; yc = float(arche(141.7)) + d; B = [-108.6, -65.2, -21.7, 21.7, 65.2, 108.6]; D = [-50, -10, 30, 62]
    C = cadre(-x0, x0, y0, yc, r, k, B, D, X[::-1], D[::-1]); n = (k + 1) * 2 + len(B) + len(D) + k + 1; h = slice(n, n + len(X)); C[h, 1] = bosse(C[h, 0]) + d; q = R_COIN + d; a = np.radians(180 + 90 * np.arange(k + 1) / k); C[:k + 1] = np.stack([-x0 + q + q * np.cos(a), y0 + q + q * np.sin(a)], 1); a = a + math.pi / 2; m = k + 1 + len(B); C[m:m + k + 1] = np.stack([x0 - q + q * np.cos(a), y0 + q + q * np.sin(a)], 1); return C, h


def languette(H, d=0.0):
    """Contour de l'incrustation GARMIN (rainure), agrandi de d."""
    n = 28 if H else 10; u = np.linspace(-1, 1, 2 * n + 1); X = u * 51.3; y = rainure(X); bas = np.stack([X, np.minimum(y, 107.6)], 1); haut = np.stack([X[::-1], np.full(len(X), 108.25)], 1); C = np.vstack([bas, haut]); return decale(C, -d) if d else C


def lettres_garmin(H=0):
    """Contours (exterieur, trou ou None) des six lettres GARMIN, en mm autour de leur milieu : 22,8 x 3,8 mm (photo 01c)."""
    k = 9 if H else 4; arc = lambda cx, cy, rx, ry, a0, a1, n: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    G = arc(.54, .5, .54, .5, 38, 322, 3 * k) + [(1.03, .235), (1.03, .56), (.56, .56), (.56, .375), (.80, .375), (.80, .285)] + arc(.54, .5, .315, .295, 318, 46, 3 * k)
    A_ = [(0, 0), (.245, 0), (.335, .20), (.785, .20), (.875, 0), (1.12, 0), (.70, 1), (.42, 1)]; At = [(.41, .37), (.56, .72), (.71, .37)]
    R_ = [(0, 0), (.235, 0), (.235, .345), (.455, .345), (.705, 0), (.995, 0), (.715, .385)] + arc(.655, .68, .32, .32, -58, 90, k) + [(0, 1)]; Rt = [(.235, .535), (.235, .81), (.60, .81)] + arc(.60, .6725, .13, .1375, 90, -90, max(2, k // 2))[1:-1] + [(.60, .535)]
    M_ = [(0, 0), (.215, 0), (.215, .66), (.485, 0), (.715, 0), (.985, .66), (.985, 0), (1.20, 0), (1.20, 1), (.865, 1), (.60, .335), (.335, 1), (0, 1)]; I_ = [(0, 0), (.235, 0), (.235, 1), (0, 1)]; N_ = [(0, 0), (.215, 0), (.215, .67), (.735, 0), (1.0, 0), (1.0, 1), (.785, 1), (.785, .33), (.265, 1), (0, 1)]
    X = [(G, None, 1.05), (A_, At, 1.12), (R_, Rt, 1.0), (M_, None, 1.20), (I_, None, .235), (N_, None, 1.0)]; e = .085; tot = sum(w for *_, w in X) + e * 5; s = 3.8; x = -tot / 2; O = []
    for c, t, w in X: f = lambda L: np.array([((a + x) * s, (b - .5) * s) for a, b in L]); q = f(c); O.append((q if aire(q) > 0 else q[::-1], None if t is None else (f(t) if aire(f(t)) > 0 else f(t)[::-1]))); x += w + e
    return O


def gdu_bas():
    """Forme basse du GDU : boucles de quadrangles suivies autour de la fenetre (bord, pied et crete de la marche, fenetre, biseau), rangees calees sur les touches et les fentes de carte. Les vis sont cuites."""
    p = Fab(); G = "cadre_garmin"; ch = .45; zf = z_plateau(0); a, b = LT / 2 + JT, HT / 2 + JT; yb, yh = YT - b, YT + b; xm = SD[0][0] - 1.55
    BX = sorted(x + s * a for x in XT for s in (-1, 1)); R_ = [82, 71, 59.3, 46, 32.6, 24.3, 10.6, -3.1, -20, -38, -56, -74]; TX = [122, 96, 72, 54, 43, 37, 32, 27, 21, 14, 7]; TX = TX + [0] + [-x for x in reversed(TX)]
    arc = lambda cx, cy, r, A: [(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in A]; mir = lambda L: [(-x, y) for x, y in reversed(L)]; Q = (180, 202.5, 225, 247.5, 270)

    def ext(d):                                        # bord exterieur, 0 = coin haut gauche, puis on descend
        r = 5 - d; g = arc(-W + 5, HH - 5, r, (135, 157.5, 180)) + [(-W + d, v) for v in [97.4, 90.4] + R_] + arc(-W + 5, -HH + 5, r, Q) + [(-140.7, -HH + d)]; t = arc(W - 5, HH - 5, r, (67.5, 90)) + [(x, HH - d) for x in [148, 136]]
        return np.array(g + [(x, -HH + d) for x in BX] + mir(g) + t + [(x, HH - d) for x in TX] + mir(t))

    def fen(d=None, box=None):                         # bord de la fenetre, memes rangs ; box : rectangle (demi-largeur, bas, haut, rayon) du bas du biseau
        if box is None: x0, y0, y1, r = 141.7 + d, -87.9 - d, float(arche(141.7)) + d, 1.6 + d; k = 1.0; h = lambda x: float(bosse(x)) + d; rb = R_COIN + d
        else: x0, y0, y1, r = box; k = x0 / 141.7; h = lambda x: y1; rb = r
        c = arc(-x0 + r, y1 - r, r, (135, 135, 157.5, 180)); g = c + [(-x0, .55 * (y1 - r) + .45 * 82)] + [(-x0, v) for v in R_] + arc(-x0 + rb, y0 + rb, rb, Q); g += g[-1:]; t = arc(x0 - r, y1 - r, r, (45, 67.5, 90)) + [(131 * k, h(131.0))]
        return np.array(g + [(x, y0) for x in BX] + mir(g) + t + [(x * k, h(x)) for x in TX] + mir(t))
    O, V = ext(ch), fen(.4); n = 23; T0 = O[0]; g0 = np.array([T0, (-155.6, 103.0), (-152.8, 97.4), (-151.0, 90.4)] + [(-150.2, v) for v in R_] + arc(-140.7, -88.0, 9.5, Q)); g0 = np.insert(g0, 1, (g0[0] + g0[1]) / 2, axis=0); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g0, axis=0), axis=1))]
    e = np.vstack([g0, [(-126.0, -97.5)]]); f0 = decale(e, -1.1 * np.r_[np.clip(l / 14.0, 0, 1), 1], ferme=False)[:-1]; f0[0] = T0; f0[-1] = (-140.7, -98.6); f0 = np.vstack([f0, f0[-1:]]); g0 = np.vstack([g0, g0[-1:]]); assert len(g0) == n == len(f0), (len(g0), len(f0))
    L = []; pl = []                                    # gauche : rampe, marche, plateau
    for i in range(n - 1): L += [(O[i], O[i + 1], f0[i + 1], f0[i]), (f0[i], f0[i + 1], g0[i + 1], g0[i])]; pl.append((g0[i], g0[i + 1], V[i + 1], V[i]))
    M = [[(-x, y) for x, y in reversed(q)] for q in L]; v_ = lambda q: sorted({round(float(y), 3) for _, y in q})
    for q in pl:                                       # droite : fentes de carte contre la crete
        r = [(-x, y) for x, y in reversed(q)]; lo, hi = min(q[0][1], q[1][1]), max(q[0][1], q[1][1]); cote = abs(q[0][0] + 150.2) < 1e-6 and abs(q[1][0] + 150.2) < 1e-6
        P4 = lambda x0, x1, a0, a1: ((x0, a0), (x1, a0), (x1, a1), (x0, a1)); xv, xc = float(V[n + 24 + 5][0]), 150.2
        if cote and any(s[1] - 1e-6 <= lo and hi <= s[2] + 1e-6 for s in SD): M.append(P4(xv, xm, lo, hi))
        elif cote and abs(lo - 24.3) < 1e-6: M += [P4(xv, xm, lo, hi), P4(xm, xc, lo, hi)]
        elif cote and abs(hi + 3.1) < 1e-6: M += [((xv, lo), (xc, lo), (xc, hi), (xm, hi)), ((xv, lo), (xm, hi), (xv, hi))]
        elif cote and abs(lo - 59.3) < 1e-6: M += [((xm, lo), (xc, lo), (xc, hi), (xv, hi)), ((xv, lo), (xm, lo), (xv, hi))]
        else: M.append(r)
    m0 = 2 * n + 24; Oh = np.vstack([O[m0 - 1:], O[:1]]); Vh = np.vstack([V[m0 - 1:], V[:1]]); L += pl + M + [(Oh[i], Oh[i + 1], Vh[i + 1], Vh[i]) for i in range(len(Oh) - 1)]
    yo, y1 = -HH + ch, float(V[n][1]); re = lambda x0, x1, a0, a1: [(x0, a0), (x1, a0), (x1, a1), (x0, a1)]
    for i in range(12):
        x0, x1 = BX[2 * i], BX[2 * i + 1]; L += [re(x0, x1, yo, yb), re(x0, x1, yh, y1)]
        if i < 11: x2 = BX[2 * i + 2]; L += [re(x1, x2, s, t) for s, t in ((yo, yb), (yb, -98.6), (-98.6, -97.5), (-97.5, yh), (yh, y1))]
    x0 = BX[0]; vb = tuple(V[n - 1]); B_ = [((-140.7, yo), (x0, yo), (x0, yb), (-140.7, -98.6)), ((-140.7, -98.6), (x0, yb), (x0, -98.6)), ((-140.7, -98.6), (x0, -98.6), (x0, -97.5), (-140.7, -97.5)), ((-140.7, -97.5), (x0, -97.5), (x0, yh), vb), (vb, (x0, yh), (x0, y1))]; L += B_ + [[(-x, y) for x, y in reversed(q)] for q in B_]
    gr = lambda x, y: 0 if y < -87 else 1 if y > 90 else 2 if x < 0 else 3
    for x, y in VIS_GDU:                               # puits des quatre vis : les mailles voisines sont refaites autour du trou
        t = rond(x, y, 2.3, 12); L, bord = perce(L, t, .35); c = bord.mean(0); w = gr(*c); p.region([bord, t], zf, G, groupe=lambda a, b, w=w: w); z = zf(t[:, 0], t[:, 1]); p.trou(t, z, z.min() - 2.4, "noir_mat")
    p.faces(L, zf, G, groupe=gr); C0, C1 = ext(0), O; z1 = zf(C1[:, 0], C1[:, 1])
    p.plan([en3(ext(-1.9), -4.0), en3(C0, -4.0)], "fond_joint"); p.mur([en3(C0, -4.0), en3(C0, z1 - ch)], G); p.plan([en3(C0, z1 - ch), en3(C1, z1)], G, groupe=gr)
    for x in XT: c = np.array([(x - a, yb), (x + a, yb), (x + a, -98.6), (x + a, -97.5), (x + a, yh), (x - a, yh), (x - a, -97.5), (x - a, -98.6)]); p.trou(c, zf(c[:, 0], c[:, 1]), -3.2, "fond_joint")
    for x, s, t in SD: m = 46 if s > 0 else 10.6; p.trou(np.array([(xm, s), (150.2, s), (150.2, m), (150.2, t), (xm, t), (xm, m)]), 1.5, -2.6, "noir_mat")
    K1 = fen(0.0); zb = np.full(len(K1), 1.1); h = np.arange(m0 + 3, len(K1) - 3); u = K1[h, 0]; zb[h] = np.minimum(1.1, 1.5 - (arche(u) - K1[h, 1]) / (arche(u) - 88.3) * 7.9); f = fen(box=(134.0, -81.0, 88.3, 1.0)); l_, hh, vm = IMG; q = fen(box=(l_ / 2 - 1, vm - hh / 2 + 1, vm + hh / 2 - 1, .3))
    p.mur([en3(V, 1.5), en3(K1, zb), en3(f, Z_VITRE)], G); p.mur([en3(f, Z_VITRE), en3(f, Z_FOND), en3(q, Z_FOND)], ["fond_joint", "dalle_eteinte"]); return lettres(p, 0)


def lettres(p, H):
    zl = 1.62 if H else 1.5                            # lettres GARMIN en relief de 0,45 mm, metal satine
    for c, t in lettres_garmin(H):
        c = c + [-.1, 102.9]; t = None if t is None else t + [-.1, 102.9]; h1 = zl + .45
        if not H: p.mur([en3(c, zl - .1), en3(c, h1)], "lettre_garmin", lmax=60); u0 = (p.ilot(), 0); p.region([c] + ([t] if t is not None else []), h1, "lettre_garmin", 0, u0)
        else: p.mur([en3(c, zl - .1), en3(c, h1 - .12), en3(decale(c, .05), h1 - .035), en3(decale(c, .12), h1)], "lettre_garmin", lmax=60); p.region([decale(c, .12)] + ([decale(t, -.12)] if t is not None else []), h1, "lettre_garmin", 0, (p.ilot(), 0))
        if t is not None: p.mur([en3(t, h1), en3(t, zl - .1)] if not H else [en3(decale(t, -.12), h1), en3(decale(t, -.05), h1 - .035), en3(t, h1 - .12), en3(t, zl - .1)], "lettre_garmin", lmax=60)
    return p


def gdu(H=0):
    if not H: return gdu_bas()
    p = Fab(); G = "cadre_garmin"; k = 10 if H else 4; zf = z_plateau(H); BX = [-140] + [(i - 6) * PAS_T for i in range(1, 12)] + [140]; DY = [-70, -30, 10, 50, 82, 91, 100]; HX = [120, 60, 0, -60, -120]
    cont = lambda d: cadre(-W + d, W - d, -HH + d, HH - d, 5 - d, k, BX, DY, HX, DY[::-1]); gr = lambda x, y: 0 if y < -87 else 1 if y > 96 else 2 if x < 0 else 3
    ch = .45 if not H else .5; C0, C1 = cont(0), cont(ch if not H else ch); z1 = zf(C1[:, 0], C1[:, 1]); prof = conge(0, 0, ch, ch, 6 if H else 1)
    p.plan([en3(cont(-1.9), -4.0), en3(C0, -4.0)], "fond_joint"); p.mur([en3(C0, -4.0), en3(C0, z1 - ch)], G); p.plan([en3(cont(d), z1 - ch + z) for d, z in prof], G, groupe=gr)
    S = [0, .12, .3, .5, .7, .9, 1.1] if H else [0, 1.1]; kt = 6 if H else 2; T = []                   # touches : trous dans la face
    for x in XT: a, b = LT / 2 + JT, HT / 2 + JT; T.append(cadre(x - a, x + a, YT - b, YT + b, .8, kt, dr=[-97.5 - s for s in reversed(S)], ga=[-97.5 - s for s in S]))
    K0, h = fenetre(H, .4); cr = crete(H); L = []; m = len(cr) // 2; g0 = cr[:m]; ga = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g0, axis=0), axis=1))]; amor = np.clip(ga / 14.0, 0, 1)
    for s in S:                                        # marche du plateau : lignes interrompues par les touches
        e = np.vstack([g0, [(-126.0, -97.5)]]); q = decale(e, -s * np.r_[amor, 1], ferme=False)[:-1]; q[0] = C1[np.argmin(np.linalg.norm(C1 - q[0], axis=1))]
        x0 = XT[0] - LT / 2 - JT; q[:, 1] = np.where(np.abs(q[:, 1] + 97.5 + s) < 1e-3, -97.5 - s, q[:, 1]); L.append(np.vstack([q, [(x0, -97.5 - s)]])); L.append(L[-1] * [-1, 1])
        for i in range(11): L.append(np.array([(XT[i] + LT / 2 + JT, -97.5 - s), (XT[i + 1] - LT / 2 - JT, -97.5 - s)]))
    V = [rond(x, y, 2.3, 24 if H else 10) for x, y in VIS_GDU]; C = [cadre(x - 1.55, x + 1.55, a, b, .7, 5 if H else 2) for x, a, b in SD]; B = [C1, K0] + T + V + C; pts = []
    if H:                                              # rainure de l'incrustation et cellules : relief de la forme haute
        R0 = languette(1, .35); B.append(R0); cel = [rond(x, y, r + .18, 48) for x, y, r in CELL_GDU]; B += cel
    p.region(B, zf, G, 24.0, groupe=gr, lignes=L)
    for c in T: p.trou(c, zf(c[:, 0], c[:, 1]), -3.2, "fond_joint", bord=.18 if H else 0, seg=3)
    for i, c in enumerate(V):
        z = zf(c[:, 0], c[:, 1]); p.trou(c, z, z.min() - 2.4, "noir_mat", cap=not H)
        if H: x, y = VIS_GDU[i]; hx = rond(x, y, 1.25, 6); p.region([rond(x, y, 2.3, 24), hx], z.min() - 2.4, "vis_noire"); p.trou(hx, z.min() - 2.4, z.min() - 3.4, "noir_mat")
    for c in C: p.trou(c, 1.5, -2.6, "noir_mat", bord=.25 if H else 0, seg=3)
    K1, _ = fenetre(H, 0.0); zb = np.full(len(K1), 1.1); u = K1[h, 0]; zb[h] = np.minimum(1.1, 1.5 - (arche(u) - K1[h, 1]) / (arche(u) - 88.3) * 7.9); f = cadre(-134, 134, -81, 88.3, 1.0, 6 if H else 2, [-108.6, -65.2, -21.7, 21.7, 65.2, 108.6], [-50, -10, 30, 62], K1[h, 0].tolist(), [62, 30, -10, -50])
    f[h, 0] = K1[h, 0] * 134 / 141.7; bis = [en3(K0, 1.5)] + ([en3(K0 + (K1 - K0) * math.sin(t), 1.5 - .4 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 5)[1:]] if H else [en3(K1, 1.1)])
    p.mur(bis + [en3(K1, zb), en3(f, Z_VITRE)], G); l, hh, vm = IMG; q = cadre(-l / 2 + 1, l / 2 - 1, vm - hh / 2 + 1, vm + hh / 2 - 1, .3, 6 if H else 2, [-108.6, -65.2, -21.7, 21.7, 65.2, 108.6], [-50, -10, 30, 62], f[h, 0].tolist(), [62, 30, -10, -50]); p.mur([en3(f, Z_VITRE), en3(f, Z_FOND), en3(q, Z_FOND)], ["fond_joint", "dalle_eteinte"])
    lettres(p, H)
    if H:
        zr = lambda a: np.full(len(a), 1.5); R1, R2 = languette(1, .35), languette(1, -.30); p.mur([en3(R1, zf(R1[:, 0], R1[:, 1])), en3(languette(1, .22), 1.05), en3(languette(1, -.12), 1.05), en3(R2, 1.62)], [G, "fond_joint", G]); p.region([R2], 1.62, G, 0, (0, 900))
        for (x, y, r), c in zip(CELL_GDU, cel): z = zf(c[:, 0], c[:, 1]); p.mur([en3(c, z), en3(rond(x, y, r + .10, 48), z - .22), en3(rond(x, y, r, 48), z - .22), en3(rond(x, y, r, 48), z + .05), en3(rond(x, y, r - .15, 48), z + .12)], ["fond_joint", "fond_joint", "cellule", "cellule"]); zc = float(z.max()) + .12; co = rond(x, y, 1.45, 48); p.region([rond(x, y, r - .15, 48), co], zc, "cellule", 0, (0, 900)); p.trou(co, zc, zc - .15, "cellule_coeur")
    return p


def vitre(l=IMG[0], h=IMG[1], z=0.0, fin="CKP_VERRE"):
    """Quadrilatere plat, coordonnees 0 a 1 dans le sens de lecture (0,0 en bas a gauche)."""
    return Piece().ajoute([(-l / 2, -h / 2, z), (l / 2, -h / 2, z), (l / 2, h / 2, z), (-l / 2, h / 2, z)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], fin)


# ------------------------------------------------------------------ structure et bandeau
OB = (0.0, 139.7206, 35.7551)                          # origine du plan « bandeau » dans le plan « ecran » (mm)
XS, YB, YH = 490.2, -112.92, 137.19                    # bord de la structure : x = 19,30 ; y = 9,11 et 18,9 pouces
VB = -26.5206                                          # bord bas du bandeau (contre la structure, v = 113,2)
HAUT = [(469.5, -16.8), (443, -11), (420, -5.3), (400, -.5), (393, 3.2), (379, 12.2), (364, 20.8), (343, 28.7), (321, 35.7), (302, 40.4), (285, 43.2), (266, 45.5), (236, 46.1), (200, 46.1), (160, 46.1), (120, 46.1), (80, 46.1), (40, 46.1)]
XF = [-460.5, -431, -402, -374, -345, -316, -287, -258, -230, -201, -172, -143, -115, -86, -57, -28.7, 0, 28.7, 57, 86, 115, 143, 172, 201, 230, 258, 287, 316, 345, 374, 402, 431, 460.5]
GMC = (14.0, -2.2, 270.4, 44.2, 5.0)                   # ouverture du GMC 711 : centre, taille, rayon


COIN = [(XS, 118.2), (486.6, 120.9), (486.1, 125.6), (475.6, 128.2), (464.5, 131.4), (452.0, 135.0)]      # haut des deux bandes laterales : sous la doublure de la casquette, puis 4 mm sous sa peau (surfaces de la zone coque, 22 h 48)


FERME_COIN = [(483.0, 112.6), (506.0, 112.6), (506.0, 120.6), (500.0, 122.6), (494.0, 123.6), (486.0, 125.4), (483.0, 126.0)]      # sous la peau de la casquette, 1,5 mm au moins


def z_struct(u): return -.8 - 1.7 * doux((np.abs(np.asarray(u, float)) - 472) / 12)


def structure(H=0):
    """Nervures et bandes entre les ecrans, joints ouverts sur 1,1 mm, retour cache derriere les toles voisines."""
    p = Fab(); F = "planche"; e = .3; k = 8 if H else 3; zs = lambda x, y: z_struct(x); gx = [-XS + e, *XF[1:-1], XS - e]; lat = [100, 60, 20, -20, -60]
    G = [(-XS, COIN[0][1])] + [(-XS, y) for y in lat] + [(-XS, YB)] + [(x, YB) for x in XF[1:-1]] + [(XS, YB)] + [(XS, y) for y in reversed(lat)] + [(XS, COIN[0][1])]; G = np.array(G, float); G1 = G.copy(); G1[:, 0] = np.clip(G[:, 0], -XS + e, XS - e); G1[:, 1] = np.maximum(G[:, 1], YB + e); zg = z_struct(G1[:, 0])
    haut = np.array(COIN[1:] + [(452, 113.2)] + [(x, 113.2) for x in reversed(XF[2:-2])] + [(-452, 113.2)] + [(-x, y) for x, y in reversed(COIN[1:])], float); O = []
    for c in (-CX, 0, CX): O.append(lambda d, c=c: cadre(c - 161.8 + d, c + 161.8 - d, -110.8 + d, 110.8 - d, 6 - d, k, reparti(c - 155.8, c + 155.8, 11), reparti(-104.8, 104.8, 11), reparti(c + 155.8, c - 155.8, 11), reparti(104.8, -104.8, 11)))
    gr = lambda x, y: (0 if y < -100 else 1 if y > 105 else 2) * 8 + int((x + 495) // 200 if abs(y) > 100 else (x + 495) // 100)
    p.region([np.vstack([G1, haut])] + [o(-e) for o in O], zs, F, 0 if H else 11.0, groupe=gr); s = conge(0, -e, e, 0, 5 if H else 1); pr = lambda d: G + (G1 - G) * (d / e)
    p.plan([en3(pr(d), zg + z) for d, z in s], F, boucle=False, groupe=gr); p.mur([en3(G, -7.0), en3(G, zg - e)], F, boucle=False); J = G.copy(); J[:, 0] = np.where(G[:, 0] < -480, -495.6, np.where(G[:, 0] > 480, 495.6, G[:, 0])); J[:, 1] = np.where(np.abs(G[:, 1] - YB) < 1e-6, -118.2, G[:, 1]); J[[0, -1], 1] = COIN[0][1] - 3.5; p.mur([en3(J, -7.0), en3(G, -7.0)], "fond_joint", boucle=False)
    for s in (1, -1): p.region([np.array([(s * x, y) for x, y in FERME_COIN][::s], float)], -7.6, "fond_joint", 0, (p.ilot(), 0))      # fond noir derriere le haut de la colonne voisine : ferme le jour du coin
    for o in O:
        c = o(0); z = z_struct(o(-e)[:, 0]); p.plan([en3(o(-e + d), z + (h_ - 0)) for d, h_ in [(0, 0)] + [(e * math.sin(t), -e * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 6 if H else 2)[1:]]], F, groupe=gr); p.mur([en3(c, z - e), en3(c, -3.4)], "fond_joint")
    return p


R_PLI = 1.1; FOND_CASQ = ([16.0, 16.27, 16.5, 16.75, 17.0, 17.2], [18.0, 20.5, 25.0, 29.0, 32.5, 33.5])      # |x| en pouces, profondeur du repli noir sous la casquette en mm


def contour_bandeau(H=0):
    """Contour du bandeau, antihoraire. Bord haut : courbe lisse par les points releves, 4 pas par intervalle en bas, 8 en haut."""
    c, i = np.array(HAUT, float), [p[1] for p in HAUT].index(46.1); h = [tuple(q) for q in lisse(c[:i + 1], 8 if H else 4)] + HAUT[i + 1:]; return np.array([(x, VB) for x in XF] + h + [(0, 46.1)] + [(-x, y) for x, y in reversed(h)], float)


def bandeau(H=0, trous=(), bords=()):
    """Tole du bandeau, plan « bandeau » : face et pli du bord. trous : ouvertures cachees par une piece posee dessus ; bords : ouvertures visibles, donnees comme fonction du retrait (arete adoucie de 0,3 mm)."""
    C = contour_bandeau(H); p = Fab(); F = "planche"; pr = conge(0, -R_PLI, R_PLI, 0, 8 if H else 2); gr = lambda x, y: 0 if x < -240 else 1 if x < -60 else 2 if x < 170 else 3
    A = [en3(decale(C, d), z) for d, z in pr]; p.plan(A, F, groupe=gr); p.region([A[-1]] + list(trous) + [b(-.3) for b in bords], 0.0, F, 30.0 if H else 14.0, groupe=gr)
    for b in bords: p.plan([en3(b(-.3 + .3 * math.sin(t)), -.3 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 6 if H else 2)], F, groupe=gr)
    return p


def dessous(H=0):
    """Retour du bandeau : dessous de 36 mm jusqu'au plan des ecrans, cotes, et repli de 8 mm en haut sous la casquette.
    Sous la casquette, le repli continue en noir jusqu'a 18 mm (33,5 mm aux epaules) puis remonte de 5 mm derriere le retour de la doublure (12 a 16,5 mm de fond chez coque, 30 aux epaules) : aucun oeil ne voit le ciel par la fente (travail/jour.py)."""
    C = contour_bandeau(H); n = len(XF); x1 = 457.7; z = np.interp(np.abs(C[:, 0]), [x1, HAUT[0][0]], [-8.0, -36.5551]); z[:n] = -36.5551; p = Fab(); p.mur([en3(C, z), en3(C, -R_PLI)], "planche")
    i = n + np.flatnonzero(np.abs(C[n:, 0]) <= x1); K = C[i]; zf = -np.interp(np.abs(K[:, 0]) / 25.4, *FOND_CASQ); O = decale(C, -5.0)[i]; p.mur([en3(O, zf), en3(K, zf), en3(K, -8.0)], "fond_joint", boucle=False); return p
