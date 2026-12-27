"""Place de la vis en T de chaque collier : angle autour de l'axe, distance a l'axe, abscisse, et position de chaque repere le long de la vis ; moindres carres sur les reperes lus dans les bandes redressees."""
from redresse import *
from scipy.optimize import least_squares
Q = PA._q2(); C2, Z = Q[:3, 3], Q[:3, 2]; Y = Q[:3, 1]; b0, b1 = PA._bas(47.2), PA._bas(37.4); B = norme(b1 - b0)
def nv(vue, c, ax):
    v = c - S2H(mire.oeil(vue)[None])[0]; n = norme(np.cross(ax, v)); return n if n[1] > 0 else -n
S2H = lambda P: np.c_[P[:, :2], -3.85 - P[:, 2]]
def bandepix(vue, P0, ax, t, r): c = P0 + ax * t; return pix(vue, H2S((c + nv(vue, c, ax) * r)[None]))[0][0]
def cale(nom, P0, ax, obs, x0=(0, 1.0, 0.0), dt=None, poids=.15):
    """obs : {repere: {vue: (t, r) lu dans la bande, ou ('px', x, y)}} ; x0 : phi (0 = vertical/outboard selon base), rho, t."""
    ax = norme(ax); e1 = np.array((1.0, 0, 0)) - ax * ax[0] if abs(ax[0]) < .9 else np.array((0, 1.0, 0)); e1 = norme(e1); e2 = np.cross(ax, e1); noms = list(obs); px = {(k, v): (np.array(o[1:], float) if o[0] == "px" else bandepix(v, P0, ax, *o)) for k in noms for v, o in obs[k].items()}; ech = 65.
    def point(x, i): phi, rho, t = x[:3]; X = e1 * math.cos(phi) + e2 * math.sin(phi); return P0 + ax * t + X * rho + np.cross(ax, X) * x[3 + i]
    def f(x): return np.r_[np.concatenate([(pix(v, H2S(point(x, noms.index(k))[None]))[0][0] - q) / ech for (k, v), q in px.items()]), poids * .5 * (x[1] - x0[1]), poids * (x[2] - x0[2])]
    best = None
    for a in np.arange(0, 2 * math.pi, .5):
        s = least_squares(f, np.r_[a, x0[1], x0[2], np.zeros(len(noms))], loss="soft_l1", f_scale=.1)
        if s.x[1] > 0 and (best is None or s.cost < best.cost): best = s
    x = best.x; X = e1 * math.cos(x[0]) + e2 * math.sin(x[0]); b = np.cross(ax, X); r = f(x)[:-2].reshape(-1, 2); print("%s : x = (%.2f, %.2f, %.2f) rho %.2f t %.2f ; vis (%.2f, %.2f, %.2f) ; reperes %s ; restes max %.2f moy %.2f in" % (nom, *X, x[1], x[2], *b, " ".join("%s %+.2f" % (k, u) for k, u in zip(noms, x[3:])), np.abs(r).max(), np.abs(r).mean())); return x
if __name__ == "__main__":
    cale("gros V", C2, Z, {"bas": {"906": (7.75, -.13), "874": (7.18, -.133)}, "haut": {"906": (7.72, .286), "874": (7.14, .305)}, "rondelles": {"906": (7.93, .976), "874": (7.5, .995)}, "filet": {"906": ("px", 1499.9, 405.9), "874": ("px", 1000.8, 515.8)}}, (0, 1.35, 8.68))
    cale("V rotule 2", C2, Z, {"tete": {"906": (-5.58, 1.158), "874": (-5.74, 1.237)}, "ecrou": {"906": (-6.79, 1.226), "874": (-6.95, 1.41)}, "bout": {"906": (-7.92, 1.316), "874": (-8.37, 1.437)}}, (0, 1.4, -5.55))
    cale("V vertical", C2, -Y, {"arriere": {"906": (2.72, -.187), "874": (2.62, -.317), "877": (2.6, -.28), "873": (2.72, -.38), "854": (2.6, -.28)}, "avant": {"906": (2.72, -.71), "874": (2.62, -.76), "877": (2.6, -.78), "873": (2.72, -.80), "854": (2.6, -.80)}}, (0, 1.0, 2.68))
    cale("V bas arriere", b0, B, {"bout": {"906": ("px", 647.2, 1188.3), "874": ("px", 432.6, 1098.2)}, "ecrou": {"906": ("px", 635.7, 1224.5), "874": ("px", 423, 1131.9)}, "haut": {"906": ("px", 624.3, 1276.7), "874": ("px", 412.4, 1171.1)}, "bas": {"874": ("px", 408.5, 1198.4)}}, (0, .95, 2.68))
    cale("V bas avant", b0, B, {"bout": {"906": ("px", 427.3, 1071.2), "874": ("px", 290.1, 1001.5)}, "haut": {"906": ("px", 411.1, 1152), "874": ("px", 278.5, 1059.6)}, "bas": {"906": ("px", 416.6, 1187), "874": ("px", 281.4, 1089.2)}}, (0, .95, 6.5))
    cale("V vanne haut", PA.C1, PA.D1, {"ecrou": {"906": ("px", 360.2, 307.5), "874": ("px", 327.7, 365.5)}, "bout": {"906": ("px", 354.1, 286.2), "874": ("px", 320, 350.2)}, "tete": {"874": ("px", 343, 396)}}, (0, 1.2, -2.95))
    cale("V vanne bas", PA.C1, PA.D1, {"bout": {"906": ("px", 249.4, 484.4), "874": ("px", 228.5, 509)}, "ecrou": {"906": ("px", 259.6, 501.3), "874": ("px", 234.5, 521.2)}, "tete": {"906": ("px", 262, 541), "874": ("px", 244, 548)}}, (0, 1.15, 1.3))
