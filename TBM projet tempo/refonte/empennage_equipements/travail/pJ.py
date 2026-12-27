# @avant _DEC
def _profil_net():
    """demi-épaisseur du profil de la dérive, débarrassée d'une ondulation : la loi mesurée gonfle le flanc à partir de 35 % de la corde, et sa pente y remonte de près d'un degré avant de redescendre, ce qui tord un reflet long sur une peinture noire. La pente est lissée de 10 à 61 % de la corde ; la forme bouge de .04 po au plus."""
    s = np.linspace(0, SC, 2441); h = s[1] - s[0]; z = E63D(s); p = np.gradient(z, s); q = p.copy()
    for i, t in enumerate(s):
        w = .05 * min(1, max(0, (t - .10) / .15)) * min(1, max(0, (SC - t) / .12))
        if w > h: k = np.exp(-.5 * ((s - t) / w) ** 2); q[i] = (k * p).sum() / k.sum()
    d = np.r_[0, np.cumsum((q[1:] + q[:-1] - p[1:] - p[:-1]) / 2) * h]; return s, d - d[-1] * np.clip((s - .10) / (SC - .10), 0, 1)
# @avant _DEC
_PN = _profil_net()
# @avant _DEC
def _E63N(s):
    s = np.asarray(s, float); return E63D(s) + np.interp(s, *_PN, right=0.0)
# @avant _DEC
def x_derive(y, a):
    """demi-épaisseur de la dérive et de la direction, comme mouv_fus_empennage.x_derive, sur le profil sans ondulation."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); l = ba_derive(y); c = l - bf_derive(y); s = np.clip((l - a) / c, 0, 1); return np.hypot(KX * c * _E63N(s), BF_DIR(y, a) * s)
def rangs_derive():
    """rangs (y au départ, y à la lèvre arrière) du pied au-dessous du saumon."""
    return [(30.5, 28.2), (32.4, 29.3), (34.5, 30.4), (37.0, 33.6), (40.0, 37.2), (43.3, 41.0), (45.6, 43.6), (47.2, 45.8), (49.4, 48.2), (55.5, 55.2), (61.7, 61.6), (68.0, 68.0), (74.5, 74.5), (81.0, 81.0), (87.4, 87.4), (93.7, 93.7)]
# @avant _DEC
def _cambre_nette():
    """ligne moyenne du plan horizontal sans le coude de son profil à 80 % de la corde : il faisait onduler d'un demi-degré le dessus des profondeurs. Écart : .02 po au plus."""
    s = np.linspace(0, 1, 2001); h = s[1]; z = M64(s); p = np.gradient(z, s); q = p.copy()
    for i, t in enumerate(s):
        w = .07 * min(1, max(0, (t - .52) / .15)) * min(1, max(0, (1 - t) / .10))
        if w > h: k = np.exp(-.5 * ((s - t) / w) ** 2); q[i] = (k * p).sum() / k.sum()
    d = np.r_[0, np.cumsum((q[1:] + q[:-1] - p[1:] - p[:-1]) / 2) * h]; return s, d - d[-1] * np.clip((s - .52) / .48, 0, 1)
# @avant _DEC
_MN = _cambre_nette()
# @avant _DEC
_y_plan0 = y_plan
# @avant _DEC
def y_plan(x, a, cote, tab=False):
    """hauteur de la face du dessus (cote = 1) ou du dessous (-1) du plan horizontal, comme mouv_fus_empennage.y_plan, sur la ligne moyenne sans coude."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); l = ba_plan(x); c = l - bf_plan(x); return _y_plan0(x, a, cote, tab) - CAMBRE(x) * c * np.interp(np.clip((l - a) / c, 0, 1), *_MN)
# @avant _DEC
def milieu_plan(x, a): return .5 * (y_plan(x, a, 1) + y_plan(x, a, -1))
