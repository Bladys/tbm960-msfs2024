from rempl import rempl
rempl("50_relief.py", [
 ("(18.2, -.30, .00, .35), (22.2, -.30, .00, .35), (22.8, -.44, .00, .35), (23.2, -.71, .00, .35), (23.5, -1.10, .01, .36), (23.8, -1.27, .11, .49), (24.1, -1.33, .22, .70), (24.4, -1.36, .24, 1.05), (24.7, -1.37, .17, 1.05), (25.0, -1.38, .08, .91), (25.4, -1.38, None, .87), (26.6, -1.38, None, .87),",
  "(18.2, -.30, .00, .35), (23.60, -.30, .00, .35), (23.62, -1.38, None, .87), (26.6, -1.38, None, .87),"),
 ("def flou(g, k):", '''# Au coin arriere bas, la levre rentre de 1,38 in derriere un arrondi de 1,3 in : les normales du contour s'y croisent. La paroi y est faite de deux pans droits, l'appui et le montant, raccordes par un conge.
def _pan(s0, s1, s):
    k = (LV0[:-1] > s0) & (LV0[:-1] < s1); c = CV0[k].mean(0); t = np.linalg.svd(CV0[k] - c)[2][0]; n = np.array([t[1], -t[0]]); return (c, n * np.sign((c - V0.mean(0)) @ n)) + tuple(float(v) for v in paroi_v(s))


COIN = [_pan(14.0, 22.0, 19.0), _pan(25.7, 30.5, 28.0)]; R_COIN = 1.0
X_COIN = np.linalg.solve(np.array([COIN[0][1], COIN[1][1]]), [COIN[0][0] @ COIN[0][1], COIN[1][0] @ COIN[1][1]]); T_COIN = [_n((c[0] - X_COIN) - ((c[0] - X_COIN) @ c[1]) * c[1]) for c in COIN]


def coin_v(q, h):
    """distance signee a la paroi du coin arriere bas, positive du cote de la glace : q (n, 2) dans (u, a), h = -2,6 - d"""
    a, b = (np.maximum((m + v * h - (q - c) @ n) / math.hypot(1, v), (m + p * h - (q - c) @ n) / math.hypot(1, p)) for c, n, m, v, p in COIN); return -i2(-a, -b, R_COIN)


def flou(g, k):''')])
rempl("60_champs.py", [
 ('    h = -2.6 - r[2]; return np.maximum((r[12] + r[14] * h - r[4]) / np.sqrt(1 + r[14] ** 2), (r[12] + r[9] * h - r[4]) / np.sqrt(1 + r[9] ** 2))',
  '''    h = -2.6 - r[2]; p = np.maximum((r[12] + r[14] * h - r[4]) / np.sqrt(1 + r[14] ** 2), (r[12] + r[9] * h - r[4]) / np.sqrt(1 + r[9] ** 2)); q = r[:2].T - X_COIN; k = (1 - lisse_(q @ T_COIN[0], 3.0, 4.2)) * (1 - lisse_(q @ T_COIN[1], 3.0, 4.2)); i = np.nonzero(k > 0)[0]
    if len(i): p[i] += k[i] * (coin_v(r[:2, i].T, h[i]) - p[i])
    return p''')])
