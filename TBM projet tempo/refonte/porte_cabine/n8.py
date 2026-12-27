# -*- coding: utf-8 -*-
# coussin de la poche d'accoudoir : un seul coussin clair, assise derriere le bourrelet et dossier en demi-lune


def _dossier(a):
    """haut du coussin de l'accoudoir a la station a : demi-lune plate."""
    t = np.clip((np.asarray(a, float) + 235.0) / 12.1, 0, 1); return 2.95 + 2.85 * np.sin(np.pi * t) ** .55


def coussin_accoudoir():
    """coussin clair de la poche d'accoudoir : assise derriere le bourrelet, puis dossier en demi-lune contre le fond de la poche, sous le bouton de deverrouillage [E] demande du joueur (richesse de 930_8), poche et bourrelet [M]."""
    a = np.array([-234.86, -234.72, -234.35, -233.6, -232.4, -230.7, -228.95, -227.2, -225.5, -224.3, -223.55, -223.18, -223.04]); k = np.array([.10, .45, .75, .95, 1, 1, 1, 1, 1, .95, .75, .45, .10]); r0 = _ligne_rebord(a); xb = lambda y, i: float(x_bosse(y, a[i])); S_ = []
    for i in range(len(a)):
        x0, y0, h, e = r0[i, 0] + .24, r0[i, 1], float(_dossier(a[i])), k[i]; f = lambda y: y0 + .55 + (h - y0 - .55) * y; m = (x0 + xb(y0 + .5, i)) / 2; u = lambda y, d: (xb(y, i) - d, y)
        S_.append([(x0, y0 - .12), (x0 + .02, y0 + .10 + .16 * e), (m, y0 + .16 + .20 * e), u(f(0) - .05, .05 + .27 * e), u(f(.22), .04 + .24 * e), u(f(.50), .04 + .22 * e), u(f(.78), .035 + .19 * e), u(f(.94), .03 + .13 * e), u(f(1.0), .015 + .03 * e), u(f(1.0), -.05), u(f(.5), -.06), u(f(0) - .1, -.06), (m, y0 - .14)])
    return lisse(loft([np.array([(*p, v) for p in q]) for q, v in zip(S_, a)], "cuir_clair"), 60)


def couture_coussin():
    """couture sombre qui suit la demi-lune, a sept millimetres du bord du dossier."""
    a = np.linspace(-234.0, -223.85, 15); y = _dossier(a) - .42; P = np.stack([x_bosse(y, a) - .2, y, a], 1); X_, N_ = RB.sur_maillage(_OBJ["coussin"], P, dehors=(-1.0, .2, 0)); return RB.ruban(X_, N_, "couture_sombre", leve=.006)
