def _fin_contour(CB_, tol=.0075, mini=.40, maxi=2.6):
    """contour de la porte, arrondi (les coins du contour commun sont des lignes brisees) et dont le pas suit la courbure vue dans l'espace : fleche d'environ .2 mm dans les coins comme le long du flanc."""
    Q = np.vstack([CB_, CB_[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = 4000; s = np.linspace(0, l[-1], n, endpoint=False); c = np.stack([np.interp(s, l, Q[:, i]) for i in (0, 1)], 1); h = l[-1] / n
    moy = lambda x, m: sum(np.roll(x, i, 0) for i in range(-m, m + 1)) / (2 * m + 1)
    for _ in range(2): c = moy(c, int(.21 / h))
    m = int(.55 / h); X = K.point(c); t = np.roll(X, -m, 0) - np.roll(X, m, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); k = np.linalg.norm(np.roll(t, -m, 0) - np.roll(t, m, 0), axis=1) / (2 * m * h)
    p = np.clip(np.sqrt(8 * tol / np.maximum(moy(k, m), 1e-5)), mini, maxi); p = np.minimum.reduce([np.roll(p, i) for i in range(-2 * m, 2 * m + 1, max(1, m // 2))]); u = np.r_[0, np.cumsum(h / moy(p, m))]; g = np.linspace(0, u[-1], int(math.ceil(u[-1])) + 1)[:-1]; v = np.interp(g, u, np.r_[s, l[-1]]) / h
    i = np.floor(v).astype(int); f = (v - i)[:, None]; return c[i % n] * (1 - f) + c[(i + 1) % n] * f



C = _fin_contour(CB); W = T._dehors(C); L = T.longueur(C); LT = L[-1]
