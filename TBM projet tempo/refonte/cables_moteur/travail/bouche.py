from base_cm import *
from proj import *
from scipy.optimize import least_squares
V = lambda x, y, s: np.array([x, y, -3.85 - s], float)
for n, q in dict(sol0=V(9.87, -7.17, 35.25), sol1=V(9.8, -8.0, 40.0), arceau_36=V(9.87, -7.17, 35.25), arceau_31=V(13.05, -3.1, 35.25), boite=PA._boitier_jonction()[:3, 3], gaine_rouge=V(13.95, -4.2, 37.35)).items(): print(n, S(q), "906", png("906", [q])[0].round(), "877", png("877", [q])[0].round())
R906 = np.array([(680, 1060), (690, 1056.4), (702, 1057), (716, 1062.4), (728, 1072), (740, 1084), (750, 1096), (755, 1108)], float)
R877 = np.array([(263, 1156), (265, 1149), (272, 1144), (282, 1141.6), (292, 1144.4), (302, 1151), (310, 1160), (317, 1170), (320, 1178)], float)
def cercle(c, n, R, k=72):
    n = n / np.linalg.norm(n); u = np.cross(n, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); a = np.linspace(0, 2 * np.pi, k, endpoint=False); return c + R * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v))
def dist(P, Q):                                            # distance de chaque point P au contour ferme Q
    A, B = Q, np.roll(Q, -1, 0); d = B - A; t = np.clip(((P[:, None] - A) * d).sum(-1) / (d * d).sum(-1), 0, 1); return np.linalg.norm(P[:, None] - (A + d * t[..., None]), axis=-1).min(1)
def f(x):
    c, n, R = x[:3], np.array([math.sin(x[3]) * math.cos(x[4]), math.sin(x[4]), math.cos(x[3]) * math.cos(x[4])]), x[5]; Q = cercle(c, n, R)
    return np.r_[dist(R906, np.array(png("906", Q))), dist(R877, np.array(png("877", Q))), .3 * (R - .6)]
