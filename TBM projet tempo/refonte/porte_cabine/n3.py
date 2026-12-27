CREUX_N, AF_NICHE = .38, 8.42                                    # le fond moule est en retrait du gabarit de l'escalier, que ses bossages rejoignent ; haut du renfoncement, au-dessus de l'escalier releve (8,2)


def _boite(y, a, y0, y1, a0, a1, r):
    """distance signee a un rectangle arrondi du plan (y, a)."""
    p, q = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r, np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; return np.minimum(np.maximum(p, q), 0) + np.hypot(np.maximum(p, 0), np.maximum(q, 0)) - r


def relief(y, a):
    """bossages moules du fond du renfoncement, hauteur vers la cabine : coin bas avant, capot du crochet 1 a bords en pente, deux marches du coin bas arriere, marche du coin haut arriere [M] figure 7.2.4, F-HAHF."""
    b = lambda s, h, l: h * rampe(-s, 0, l)
    return np.max([b(_boite(y, a, -30, -9.1, -202.45, -190, .95), .36, .15), b(_boite(y, a, -30, -7.6, -210.2, -205.3, 1.0), .30, .42), b(_boite(y, a, -12.9, -11.55, -230, -216.9, .5), .36, .14), b(_boite(y, a, -30, -12.2, -217.3, -213.7, .5), .30, .14), b(_boite(y, a, 3.8, 30, -230, -215.9, .35), .34, .14)], 0)


def x_fond(y, a):
    """fond du renfoncement ou se range l'escalier."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return X_ESC(y, np.clip(a, -219.6, -200.4)) + .02 + CREUX_N - relief(y, a)


S1Y = lambda a: np.interp(a, _b0a, _b0t[:, 1]) + L_BANDE * T_B[1]          # hauteur du bout de la bande noire, ou commence le renfoncement


def champ_caisson(P):
    """garniture avant d'une seule piece : montant, bandeau, parois et fond du renfoncement avec ses bossages, grand conge du bas."""
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx; xf = x_fond(y, a); s1 = S1Y(a); w = w_bande(x, y, a); k = rampe(a, -199.75, -199.35)
    corps = _smax(x_face(y, a) - x, (np.interp(x, *_PIED) - y) * k + (w + .03) * (1 - k), r=.5); corps = _smax(corps, np.minimum(d + 1.30, (x - xf - .14) * .95), AF_SEP - a, a - AF_AV, y - (Y_TAB - EP_TAB - .01), r=.09)
    q = _smax((x - xf) * .96, s1 + .05 - y, r=1.9); q = _smax(q, a - NICHE[0] - .28 * rampe(-y, 12.0, 12.8), NICHE[1] - a, y - AF_NICHE, r=.32); return np.maximum(_smaxv(corps, -q, .05 + .09 * rampe(y, s1 + .3, s1 + 1.4)), -_CYL[2](P))


_BY = [-14.5, -13.0, -11.0, -9.5, -8.0, -6.0, -4.0, -2.0, .3, 2.0, 2.9, 3.9, 5.0, 6.0, 8.4]
_BT = {-220.05: [18.64, 18.87, 19.46, 19.91, 20.13, 20.18, 20.10, 20.01, 19.90, 19.81, 19.75, 19.68, 19.60, 19.50, 19.35],
       -220.9: [18.60, 18.78, 19.25, 19.72, 20.02, 20.25, 20.35, 20.42, 20.47, 20.45, 20.46, 20.44, 20.34, 20.20, 19.85],
       -222.0: [18.47, 18.65, 19.00, 19.45, 19.90, 20.40, 20.75, 21.00, 21.20, 21.25, 21.42, 21.45, 21.28, 21.05, 20.45],
       -223.5: [18.25, 18.50, 18.95, 19.40, 19.90, 20.50, 20.93, 21.23, 21.48, 21.55, 22.32, 22.50, 22.15, 21.78, 21.00],
       -226.0: [17.90, 18.20, 18.72, 19.25, 19.78, 20.40, 20.90, 21.25, 21.50, 21.57, 22.55, 22.82, 22.40, 21.92, 21.20],
       -229.0: [17.45, 17.85, 18.50, 19.00, 19.50, 20.10, 20.65, 21.05, 21.35, 21.45, 22.45, 22.72, 22.30, 21.82, 21.15],
       -232.0: [16.95, 17.40, 18.10, 18.55, 18.95, 19.45, 19.95, 20.45, 20.90, 21.12, 22.10, 22.38, 22.02, 21.57, 21.00],
       -234.6: [16.52, 17.05, 17.80, 18.22, 18.58, 19.02, 19.45, 19.80, 20.20, 20.50, 21.20, 21.40, 21.28, 21.08, 20.75],
       -236.3: [16.25, 16.85, 17.68, 18.10, 18.45, 18.90, 19.38, 19.52, 19.66, 19.76, 19.86, 19.93, 20.02, 20.10, 20.20],
       -238.8: [15.90, 16.70, 17.62, 18.06, 18.42, 18.88, 19.36, 19.50, 19.62, 19.70, 19.76, 19.83, 19.92, 20.00, 20.10]}


def _ligne_rebord(a):
    """crete du rebord de l'accoudoir : le bourrelet que la main saisit [M] ligne claire de la photo de la cabine."""
    a = np.asarray(a, float); y = np.interp(a, [-236.2, -235.2, -233.0, -230.0], [2.75, 2.45, 2.12, 2.0]); return np.stack([x_bosse(y, a) + np.interp(a, [-236.2, -235.4, -234.4, -223.4, -222.4, -221.6], [.30, .16, .10, .10, .16, .30]), y + .06, a], 1)


def _bourrelet():
    a = np.linspace(-236.2, -221.6, 19); return B.boudin(_ligne_rebord(a), np.interp(a, [-236.2, -235.0, -222.9, -221.6], [.10, .25, .25, .10]))


_JX, _JYP, _JB = (lambda a: np.interp(a, _AJ, _XJ)), np.array([_y_pli(v) for v in _b0a]), (lambda a: np.interp(a, _AJ, _XB))      # jupe : pli et bord bas en fonction de a
G_ENCOCHE = (.92, 1.02)                                          # demi-largeur des encoches des crochets 2 et 3 [M] figure 7.2.4 (46 et 52 mm)


def champ_bosse(P):
    """garniture arriere d'une seule piece : bosse, accoudoir et son bourrelet, jupe du bas pleine jusqu'a la bande noire, pli arrondi, deux encoches nettes, bout arriere ferme."""
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx; w, u = w_bande(x, y, a), u_bande(x, y, a); yy = np.maximum(y, -14.4); face = (x_bosse(yy, a) - x - .26 * (yy - y)) * .94
    px, py, bx = _JX(a), np.interp(a, _b0a, _JYP), _JB(a); tx, ty = bx - px, Y_BAS - py; l = np.hypot(tx, ty); jupe = ((x - px) * ty - (y - py) * tx) / l; ub = u_bande(bx, np.full(len(a), Y_BAS), a)
    ar = np.interp(y, [-16.95, -14.4, -13.0], [-238.02, -237.95, float(_a_ar(-13.0))]); ar = np.where(y > -13, _a_ar(y), ar) - a; q = _smax(face, jupe, r=.42); q = _smax(q, _smax(ub - u, np.where(u < 3.2, ar, -9.0), r=1.0), r=.13); q = _smax(q, ar, r=.22)
    q = B._u2(q, _BOUR[0](P), .10); q = _smax(q, d + 1.30, a - (AF_SEP - .04), y - (Y_TAB - EP_TAB - .01), r=.08); q = np.maximum(q, np.minimum(-.25 - w, 2.9 - u))
    for v, g in zip(A_CR[1:], G_ENCOCHE): q = _smax(q, -np.maximum(_smax(np.abs(a - v) - g, u - 2.76, r=.24), -.4 - w), r=.045)
    O = AXE(a); arc = np.hypot(18.585 - O[:, 0], -14.43 - O[:, 1]) + .10 - np.hypot(np.minimum(x, 18.64) - O[:, 0], y - O[:, 1]) - np.maximum(x - 18.64, 0) * 3; q = _smax(q, np.minimum(arc, -13.9 - y), r=.05)      # rien au-dessus de l'arc que decrit le nez du plancher
    return np.maximum(np.maximum(q, -_CYL[0](P)), -_CYL[1](P))


_BOUR = []


def garniture_basse():
    _CYL[:] = _logements(); _BOUR[:] = [_bourrelet()]
    q = moule(champ_caisson, (18.0, -15.2, -221.0), (25.4, Y_TAB - .3, -197.6), "PC_GARNI_BAS", 6800, fin="garniture_noire", pas=.08, vif=.012)
    r = moule(champ_bosse, (15.6, -17.6, -239.0), (24.8, Y_TAB - .3, -219.4), "PC_GARNI_BOSSE", 7200, fin="garniture_noire", pas=.08, vif=.012); return q, r


def coussin_accoudoir():
    """coussin clair pose dans la poche de l'accoudoir, derriere le bourrelet, avec son passepoil."""
    a = np.array([-234.75, -234.62, -234.3, -233.7, -232.6, -231.0, -229.0, -227.0, -225.4, -224.3, -223.75, -223.45, -223.33]); k = np.array([.30, .62, .86, .98, 1, 1, 1, 1, 1, .98, .86, .62, .30]); r0 = _ligne_rebord(a); xm = x_bosse(3.3, a) - .02; S_ = []
    x0 = r0[:, 0] + .20; c = (x0 + xm) / 2; l = (xm - x0) / 2; g = np.radians(np.linspace(0, 360, 16, endpoint=False))
    for i in range(len(a)):
        ex, ey = np.sign(np.cos(g)) * np.abs(np.cos(g)) ** .62, np.sign(np.sin(g)) * np.abs(np.sin(g)) ** .72; X_ = c[i] + l[i] * k[i] * ex; Y1 = r0[i, 1] + .24 + .10 * (X_ - x0[i]) + np.where(ey > 0, .24, .34) * k[i] * ey; S_.append(np.stack([X_, Y1, np.full(16, a[i])], 1))
    return lisse(loft(S_, "cuir_clair"), 50)


def rep_niche(y, a, d=0.0):
    """repere sur le fond du renfoncement, Z vers la cabine, X vers le nez."""
    q = lambda y, a: float(x_fond(y, a)); x = q(y, a); n = np.array([-1, (q(y + .5, a) - q(y - .5, a)), (q(y, a + .5) - q(y, a - .5))]); n /= np.linalg.norm(n); return repere(np.array([x, y, a]) + d * n, n, (0, 0, 1.0))


def lisere_niche():
    """filet clair au pied du renfoncement, contre la bande noire, et la petite patte claire de son bout avant [M] F-HAHF."""
    a = np.array([-198.20, -198.9, -199.6, -200.6, -203.0, -206.5, -210.0, -213.5, -217.0, -219.38]); uh = np.interp(a, [-200.6, -198.2], [2.95, 3.34]); sec = [(-.075, -.02), (-.075, .055), (-.045, .085), (.03, .085), (.065, .05), (.065, -.02)]
    p = loft([le_bas(v, [(h + u, .035 + w) for u, w in sec]) for v, h in zip(a, uh)], "alu_brut"); M_ = np.eye(4); q = b0(-198.35)[0] + 3.30 * T_B + .06 * N_B; M_ = repere((*q, -198.35), (*N_B, 0.0), (0, 0, 1.0)); return lisse(p + bloc(rect(.42, .34, .06, 0, 0, 45), -.02, .075, .02, "plaque_alu").T(M_), 40)


def details_niche():
    """bouchon du fond, sangle de tirage en S avec sa boucle, sa fente et sa plaquette a deux vis claires [M] F-HAHF, N960DH, figure 7.2.4."""
    p = revolution([(-.03, 0), (-.03, .92), (.045, .92), (.075, .885), (.08, .80), (.055, .70), (.012, .655), (.012, .50), (.050, .465), (.060, .43), (.045, .40), (.030, 0)], 32, "noir_satin", fins=["garniture_noire"] * 6 + ["noir_satin"] * 5).T(rep_niche(-7.0, -211.5))

    def bande(Q, l, e, h, fin):
        f = np.array(G.souple([(y, a, 0) for y, a in Q], .95))[:, :2]; n = len(f); M_ = [rep_niche(y, a) for y, a in f]; t = np.gradient(f, axis=0); S_ = []; s = np.linspace(0, 1, n); hh = h * np.sin(np.pi * s) ** .8; bo = np.interp(s, [0, .04, .96, 1], [.86, 1, 1, .86])
        for m, (dy, da), z, k in zip(M_, t, hh, bo): u = m[:3, 1] * dy + m[:3, 0] * da; u /= np.linalg.norm(u); w = np.cross(m[:3, 2], u); S_.append([m[:3, 3] + k * x * w + (zz + z) * m[:3, 2] for x, zz in ((-l / 2, -.01), (-l / 2, e * .6), (-l / 2 + .035, e), (l / 2 - .035, e), (l / 2, e * .6), (l / 2, -.01))])
        return loft(S_, fin)
    p = p + bande([(4.0, -215.2), (2.4, -214.1), (0.0, -214.45), (-2.3, -215.1), (-4.6, -215.55), (-7.0, -215.75), (-8.9, -215.35), (-10.3, -214.75), (-12.0, -214.85)], .44, .065, 0, "peinture_noire") + bande([(-4.1, -215.42), (-5.3, -214.55), (-6.8, -214.05), (-8.2, -214.35), (-9.3, -215.12)], .30, .075, .13, "cuir_noir")
    p = p + bloc(rect(.30, .86, .12, 0, 0, 30), -.02, .05, .018, "noir_satin").T(rep_niche(4.15, -215.35) @ rot("Z", 35)) + bloc(rect(1.62, .50, .14, 0, 0, 30), -.02, .055, .02, "noir_satin").T(rep_niche(-10.78, -216.65))
    for v in (-216.12, -217.18): p = p + G.bombee(.135, "visserie", 14).T(rep_niche(-10.78, v, .05))
    return lisse(p, 40)
