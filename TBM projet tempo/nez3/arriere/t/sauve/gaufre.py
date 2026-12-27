def gaufre(n=512, rangs=12):
    """Feuille d'inox gaufree du caisson [V] : rangs continus de coussins bombes, alignes d'un rang a l'autre et separes par un sillon fin. Pas mesure par transformee de Fourier
    sur les vues 877, 874, 906 et 854 : .168 in en hauteur, .166 in dans l'axe. Image repetable de 12 x 12 coussins (2,0 x 2,016 in) ; ligne 0 en haut."""
    p = n / rangs; X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5); g = np.random.RandomState(5); w = 2 * np.pi / n
    x = X / p + .030 * np.sin(w * (2 * Y + X) + 1.1) + .022 * np.sin(w * (5 * Y - 2 * X) + 4.0); y = Y / p + .035 * np.sin(w * (2 * X + Y) + .4) + .025 * np.sin(w * (5 * X - 3 * Y) + 2.0); i, j = np.floor(x).astype(int) % rangs, np.floor(y).astype(int) % rangs; u, v = x - np.floor(x) - .5, y - np.floor(y) - .5
    a = 1 + .22 * (g.rand(rangs, rangs)[j, i] - .5); q = u + .10 * (g.rand(rangs, rangs)[j, i] - .5) * (1 - (2 * u) ** 2)
    H = (np.sqrt(.605 - v ** 2) - .5958) / .182 * a * (1 - .46 * np.exp(-((.5 - np.abs(q)) / .105) ** 2)) - .10 * np.exp(-((.5 - np.abs(v)) / .035) ** 2)                 # rang en arc de cercle (pente 40 degres au sillon), creux entre deux coussins
    f = lambda k, g: sum(np.sin(2 * np.pi * (a * X + b * Y) / n + c) * d for a, b, c, d in zip(*np.random.RandomState(g).randint(-k, k + 1, (2, 14)), np.random.RandomState(g + 1).uniform(0, 6.28, 14), np.random.RandomState(g + 2).uniform(.3, 1, 14))) / 5
    h = H * p * .182 + f(2, 7) * p * .10 + f(40, 11) * p * .0035; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)      # DirectX, ligne 0 en haut : le dessous d'un bossage a le vert haut, comme au tamis
    c = np.clip(H, 0, 1); t = 1 + .035 * f(5, 21) + .06 * (c - .6); a = srgb(np.clip(np.stack([.560 * t, .550 * t, .530 * t], -1), 0, 1).astype(np.float32)); ao = np.clip(.62 + .42 * c ** .7, 0, 1)
    ecris(a, "TBM960_GAUFRE", "ALBD", SORTIE); ecris(np.dstack([ao, np.clip(.27 + .03 * f(6, 33) - .04 * c, .15, .5), np.ones((n, n))]), "TBM960_GAUFRE", "COMP", SORTIE); ecris(N * .5 + .5, "TBM960_GAUFRE", "NORM", SORTIE)
