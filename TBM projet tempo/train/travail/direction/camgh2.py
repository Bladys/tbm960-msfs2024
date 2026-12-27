from camgh import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
PT = [("trou nervure haut", (.21, 17.92, 2.60), (600, 514), 1), ("trou nervure bas", (.21, 16.40, 2.60), (581, 602), 1), ("tete vis petite oreille", (.90, 22.146, 3.64), (685, 296), 1), ("alesage petite oreille", (1.43, 21.95, 2.55), (729, 338), 1), ("axe chrome gauche", (-1.55, 21.95, 2.55), (530, 349), 1), ("axe chrome droite", (.42, 21.95, 2.55), (656, 345), 1), ("encre centre", (2.20, 26.17, 1.416), (828, 169.6), 1), ("encre debut", (1.72, 26.17, 1.416), (793, 168.5), .5), ("encre fin", (2.68, 26.17, 1.416), (864, 170.5), .5)]
P = np.array([T(*p) for _, p, _, _ in PT]); M = np.array([m for *_, m, _ in PT], float); w = np.array([w for *_, w in PT]); R0, t0 = np.array(C["R"]), np.array(C["t"]); G = P.mean(0)
def cam(q): R = Ro.from_rotvec(q[:3]).as_matrix() @ R0; return R, t0 + R0 @ G - R @ G + q[3:6], C["f"] * math.exp(q[6])
def montre(q):
    R, t, f = cam(q); e = pj(P, R, t, f) - M; pos = -R.T @ t; print("  camera T", np.round(K.h(*pos), 2), "f %.1f" % f)
    for (n, *_), a in zip(PT, e): print("  %-26s ecart modele - photo  %+6.1f %+6.1f" % (n, *a))
def bandes_(q, L=((25.55, 3.75), (24.77, 3.75), (25.16, 3.75))):
    R, t, f = cam(q)
    for y, z in L: print("   barre Y %.2f Z %.2f : bord haut / bas a x=3 : %s %s   a x=-1.5 : %s %s" % (y, z, *[np.round(pj([T(*p)], R, t, f)[0], 0) for p in ((3, y + .24, z + .2), (3, y - .24, z - .2), (-1.5, y + .24, z + .2), (-1.5, y - .24, z - .2))]))
if __name__ == "__main__":
    print("camera K"); montre(np.zeros(7)); bandes_(np.zeros(7))
    for sf, nom in ((.02, "focale tenue"), (.5, "focale libre")):
        s = least_squares(lambda q: np.r_[((pj(P, *cam(q)) - M) * w[:, None]).ravel() / 3, q[6] / sf], np.zeros(7), x_scale=[.05] * 3 + [1] * 3 + [.1]); print(nom, "cout", round(s.cost, 1)); montre(s.x); bandes_(s.x)
