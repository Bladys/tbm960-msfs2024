# -*- coding: utf-8 -*-
# flanc arriere de la bosse : une surface reglee du mur du chant au bord de la face, sans tranchee


def _bout_arriere():
    """flanc arriere de la garniture basse, hauteur par hauteur : son pied contre le mur du chant (a, x), puis dans le coin contre le bout de la bande noire, et le bord de la face vue (a, x)."""
    y = np.r_[-17.4, np.linspace(-14.4, 8.8, 59)]; am, xm, af, xf = [], [], [], []
    for v in y:
        s = lieu(max(v, -16.0), "ar"); a0 = float(pts(s, float(_sur(E_DOS, s)), 0)[0, 2]) + .06; a1 = float(_a_ar(max(v, -13.5))); a1 = max(a1, a0 + .22); w = max(v, -14.4); k = rampe(-w, 11.0, 14.4)
        am.append(a0); xm.append((float(x_peau(w, a0)) - 2.31 / float(n_x(w, a0))) * (1 - k) + 17.02 * k); af.append(a1); xf.append(float(x_bosse(w, a1)))
    return y, np.array(am), np.array(xm), np.array(af), np.array(xf)
_FA = _bout_arriere()


def flanc_arriere(x, y, a):
    """champ du flanc arriere : surface reglee a peine bombee, qui part du mur du chant et rejoint la face [M] F-HAHF, TBM 910 : la garniture part du chant, sans vide."""
    am, xm, af, xf = (np.interp(y, _FA[0], v) for v in _FA[1:]); g = (xf - xm) / (af - am); t = (a - am) / (af - am); f = np.where(t < 1, t * (1.32 - .32 * t), 1 + 1.5 * (t - 1)); return _smax((xm + (xf - xm) * f - x) / np.sqrt(1 + g * g), am - a, r=.10)


def champ_bosse(P):
    """garniture arriere d'une seule piece : bosse, accoudoir et son bourrelet, jupe du bas pleine jusqu'a la bande noire, pli arrondi, deux encoches nettes, flanc arriere qui rejoint le chant."""
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx; w, u = w_bande(x, y, a), u_bande(x, y, a); yy = np.maximum(y, -14.4); face = (x_bosse(yy, a) - x - .26 * (yy - y)) * .94
    px, py, bx = _JX(a), np.interp(a, _b0a, _JYP), _JB(a); tx, ty = bx - px, Y_BAS - py; l = np.hypot(tx, ty); jupe = ((x - px) * ty - (y - py) * tx) / l; ub = u_bande(bx, np.full(len(a), Y_BAS), a)
    q = _smax(face, jupe, r=.42); q = _smax(q, ub - u, r=.13); q = _smax(q, flanc_arriere(x, y, a), r=.34)
    q = B._u2(q, _BOUR[0](P), .10); q = _smax(q, d + 1.30, a - (AF_SEP - .04), y - (Y_TAB - EP_TAB - .01), r=.08); q = np.maximum(q, np.minimum(-.25 - w, 2.9 - u))
    for v, g in zip(A_CR[1:], G_ENCOCHE): q = _smax(q, -np.maximum(_smax(np.abs(a - v) - g, u - 2.76, r=.24), -.4 - w), r=.045)
    return np.maximum(np.maximum(q, -_CYL[0](P)), -_CYL[1](P))
