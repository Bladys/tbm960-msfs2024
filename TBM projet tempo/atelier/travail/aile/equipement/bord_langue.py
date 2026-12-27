# F-HEGM : points du bord extérieur de la langue lus sur la photo (z_langue, px affichés) -> (X local, a) sur le cylindre du capot abaissé
from horizon import *
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator as pchip
S = 3 / 1.265; Bz = pchip([-16.5, -14.2, -13.0, -12, -9.5, 9], [.24, .10, .062, .035, 0, 0])
def P(X, z, d=0.0): return mon(np.stack([X, np.sqrt(5.9 ** 2 - X ** 2) - Bz(z) - d, z], -1))
print("arête du haut de la bande (bord de la langue)")
for u, v in ((100, 215), (125, 182), (150, 158), (180, 142), (215, 130), (300, 117), (400, 113)):
    o = np.array([3390 + u / S, 1210 + v / S]); s = least_squares(lambda q: px(P(np.array([q[0]]), np.array([q[1]])))[0] - o, (2.0, -9.0), bounds=((0, -14.4), (5.5, -4))); p = P(np.array([s.x[0]]), np.array([s.x[1]]))[0]
    print("photo", (u, v), "X %.2f a %.2f" % (s.x[0], p[2]), "résidu", np.round(s.fun, 1), "hauteur sur la peau %.3f" % ((p[1] - yh(p[0], p[2])[0]) * .99))
E = np.array([(3.66, -135.4), (3.12, -136.3), (2.62, -137.3), (2.15, -138.4), (1.72, -139.7), (1.42, -141.0), (1.22, -142.3), (1.10, -143.1)]); z = (E[:, 1] - OR[2]) / math.cos(CABRE); p = P(E[:, 0], z); q = px(p)
print("bord du modèle projeté (px affichés) :", [(round((a - 3390) * S), round((b - 1210) * S)) for a, b in q]); print("hauteur sur la peau", np.round([(w[1] - yh(w[0], w[2])[0]) for w in p], 3))
