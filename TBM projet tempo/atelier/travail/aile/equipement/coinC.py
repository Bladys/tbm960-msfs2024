from multi import *
np.set_printoptions(precision=2, suppress=True)
for n, o in {"C 3 vues": dict(hegm=o2(265, 212), n694=(2976, 1986), a980=(3313, 715)), "C n694 a980": dict(n694=(2976, 1986), a980=(3313, 715)), "C hegm a980": dict(hegm=o2(265, 212), a980=(3313, 715)), "C hegm n694": dict(hegm=o2(265, 212), n694=(2976, 1986))}.items():
    L, r = resous(o); print(n, L.round(2), "rayon", np.hypot(L[0], L[1]).round(2), r)
print("coin actuel hegm", pix("hegm", [2.29, 5.52, -6.12]).round(0), "obs", o2(265, 212))
# rayons : point de chaque vue le plus proche du plan de l'oreille n=(.02,.80,.60), d=.852
def rayon_plan(k, p, n=np.array([.02, .80, .60]), d=.852):
    f = lambda q: np.r_[pix(k, np.array([q[0], q[1], (d - n[0] * q[0] - n[1] * q[1]) / n[2]])) - np.array(p)]; s = least_squares(f, [4, 5]); q = s.x; return np.array([q[0], q[1], (d - n[0] * q[0] - n[1] * q[1]) / n[2]]).round(2), np.abs(s.fun).max().round(2)
for k, p, t in (("hegm", o2(265, 212), "C hegm"), ("n694", (2976, 1986), "C n694"), ("a980", (3313, 715), "C a980"), ("a980", (3140 + (500 + 455 / 2.4) / 4, 640 + (170 + 305 / 2.4) / 4), "C a980 zoom"), ("n694", (2680 + (640 + 565 / 2.3) / 3, 1890 + (130 + 365 / 2.3) / 3), "C n694 zoom")): print(t, np.round(p, 1), rayon_plan(k, p))
