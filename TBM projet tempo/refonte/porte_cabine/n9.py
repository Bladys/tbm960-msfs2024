# -*- coding: utf-8 -*-
# flanc arriere de la bosse : une marche plate au ras du bout du chant recoit la levre du montant fixe, porte fermee


def _bout_arriere():
    """flanc arriere de la garniture basse, hauteur par hauteur : mur du chant (a), pied du flanc (a, x), bord de la face vue (a, x), profondeur de la marche. Porte fermee, la levre noire du montant fixe se couche sur la marche, .15 devant elle et .17 derriere le flanc ; dans le coin bas la levre s'efface et le flanc part droit du mur."""
    y = np.r_[-17.4, np.linspace(-14.4, 8.8, 59)]; R = []
    for v in y:
        s = lieu(max(v, -16.0), "ar"); a0 = float(pts(s, float(_sur(E_DOS, s)), 0)[0, 2]) + .06; a1 = float(_a_ar(max(v, -13.5))); a1 = max(a1, a0 + .22); w = max(v, -14.4); k = rampe(-w, 11.0, 14.4); m = float(rampe(-w, 9.2, 12.0))
        al = float(pts(s, float(e_levre(w)), -2.60)[0, 2]) + .17; ak = min(max(a0 + .02, al * (1 - m) + (a0 + .02) * m), a1 - .08); d = 2.45 * (1 - m) + (2.31 - .10 * k) * m
        R.append((a0, ak, float(x_peau(w, ak)) - d / float(n_x(w, ak)), a1, float(x_bosse(w, a1)), d + .30 * m))
    return (y, *np.array(R).T)
_FA = _bout_arriere()


def flanc_arriere(x, y, a, d):
    """champ du flanc arriere : du mur du chant une marche plate, puis un flanc a peine bombe qui monte jusqu'au bord de la face [M] F-HAHF, TBM 910 (la garniture part du chant, sans vide) ; largeur de la marche : levre du montant fixe [M] N330KT."""
    am, ak, xk, af, xf, dm = (np.interp(y, _FA[0], v) for v in _FA[1:]); t = (xk - x) / (xk - xf); c = np.clip(t, 0, 1); h = np.where(t < 0, t / 1.32, (1.32 - np.sqrt(1.7424 - 1.28 * c)) / .64 + np.maximum(t - 1, 0) / 1.5); g = (af - ak) / (xk - xf); return _smax(B._u2((ak + (af - ak) * h - a) / np.sqrt(1 + g * g), -dm - d, .22), am - a, r=.10)
