import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from tf import *
from scipy.optimize import least_squares
for ya in (-23.2, -23.1):
    F = np.array([-2.96, ya, -73.0])
    def R(p, x=None):
        T = np.array([p[0] if x is None else x, p[1 if x is None else 0], -92.0]); d = (T - F) / (T[2] - F[2]); r = res(F + d * -9.0, F + d * -19.0, .58); return np.concatenate([v / 3 / np.sqrt(len(v)) for _, v in r])
    s = least_squares(R, [-4.4, -24.0]); essai("libre x,y (%.1f)" % ya, (s.x[0], s.x[1], -92), .58, F); print("   x %.2f y %.2f" % tuple(s.x)); s = least_squares(lambda p: R(p, -4.4), [-24.0]); essai("x -4.40 (%.1f)" % ya, (-4.4, s.x[0], -92), .58, F)
# place du collier (bord avant, bord arriere) sur l'axe retenu
for T in ((-4.40, -24.0, -92.0), (-4.40, -23.95, -92.0)):
    F = np.array([-2.96, -23.2, -73.0]); T = np.array(T); d = (T - F) / np.linalg.norm(T - F); cam = lignes("z1p"); S = np.linspace(0, 20, 401); X = F + S[:, None] * d; c = cam.pj(X)[:, :2]
    for nom, p in (("boulon", CH), ("bord arriere du collier", BOUT_AR.mean(0)), ("bord avant du collier", CAP.mean(0)), ("tige, haut", (712, 317)), ("oeil", (672, 345))): i = np.linalg.norm(c - p, axis=1).argmin(); print("   ", nom, "a = %.2f" % X[i, 2], "ecart px %.0f" % np.linalg.norm(c[i] - p))
