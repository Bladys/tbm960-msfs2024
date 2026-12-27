# fils, connecteurs et tringle au-dessus de la tablette : recalage sur LVYd (abscisses x supposees, y et a lus)
from camera import *
A = charge("LVYd_j"); g = lambda q, x: A.sur_plan(np.array([q], float), 0, x)[0]; P = lambda X: np.round(A.proj(np.atleast_2d(np.array(X, float))), 1).tolist()
print("trajet actuel des fils", P([(16.75, 9.42, -75.98), (15.6, 8.96, -77.39), (14.6, 8.55, -78.85), (13.95, 8.36, -79.85), (13.32, 8.26, -80.88), (12.8, 7.98, -81.6), (11.9, 7.93, -82.6)]))
for x, q in ((17.0, (843, 226)), (16.4, (848, 229.5)), (15.4, (855, 234)), (14.6, (862, 238.5)), (13.9, (870, 243.5)), (13.3, (878, 248)), (12.8, (884, 251.5)), (12.3, (890, 254))): print("  fils x %.1f %s -> %s" % (x, q, np.round(g(q, x), 2)))
v = A.rayon(np.array([(910, 238)], float))[0]; print("regard", np.round(v, 3), "echelle", 12.2)
def bout(b, t, x0, l):
    B0 = g(b, x0); L = []
    for dx in np.arange(-.3, 1.05, .01): T1 = g(t, x0 + dx); L.append((abs(np.linalg.norm(T1 - B0) - l), dx, T1))
    m = [q for q in L if q[0] < .03] or [min(L, key=lambda q: q[0])]; q = max(m, key=lambda q: q[1]); d = q[2] - B0; return np.round(B0, 2), np.round(d / np.linalg.norm(d), 2), round(float(np.linalg.norm(d)), 2)
for nom, b, t, x0, l in (("C1", (881, 241), (890.5, 232), 13.05, 1.08), ("C2", (912, 242), (913.5, 231), 12.95, 1.08), ("C3", (931.5, 243), (937.8, 237), 12.95, 1.00)): print(nom, *bout(b, t, x0, l))
print("tringle : haut", np.round(g((952, 224), 13.1), 2), "bas", np.round(g((948.7, 249), 13.1), 2), " actuelle", P([(13.1, 11.6, -87.05), (13.1, 7.73, -87.05)])); print("bord de la tablette", P([(13.4, 8.02, -80), (13.4, 8.02, -87)]))
