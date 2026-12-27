L = [('''def ecart(th, a):''', '''def theta_y(y, a, cote=1):
    """comme S.theta_y, sur la surface lisse."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = np.abs(S.theta_y(y, a, 1))
    for _ in range(5): f = lambda t: S.YC(a) + rayon(t, a) * np.cos(t); v = f(t); d = (f(t + 1e-3) - f(t - 1e-3)) / 2e-3; t = np.clip(t - np.clip((v - y) / np.where(np.abs(d) > 1e-3, d, -1e9), -.02, .02), 1e-4, PI - 1e-4)
    return cote * t


def theta_x(x, a, dessous=False):
    """comme S.theta_x, sur la surface lisse."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); t = np.abs(S.theta_x(np.abs(x), a, dessous))
    for _ in range(5): f = lambda t: rayon(t, a) * np.sin(t); v = f(t); d = (f(t + 1e-3) - f(t - 1e-3)) / 2e-3; t = np.clip(t - np.clip((v - np.abs(x)) / np.where(np.abs(d) > 1e-3, d, 1e9), -.02, .02), 0, PI)
    return np.where(x < 0, -1, 1) * t


class Peau:
    """remplace le module surface_fuselage pour une piece posee sur la peau maillee : memes noms, surface lisse ; le reste (YC, pchip, lisse, a_couture...) vient de S."""
    def __getattr__(self, n): return getattr(S, n)
    rayon = staticmethod(lambda th, a, brut=False: rayon(th, a)); point = staticmethod(lambda th, a, d=0.0: point(th, a, d)); normale = staticmethod(lambda th, a, e=4e-3, da=.12: normale(th, a, e, da)); theta_y = staticmethod(theta_y); theta_x = staticmethod(theta_x); flanc = staticmethod(lambda y, a, cote=1, d=0.0: point(theta_y(y, a, cote), a, d))


def ecart(th, a):''')]
