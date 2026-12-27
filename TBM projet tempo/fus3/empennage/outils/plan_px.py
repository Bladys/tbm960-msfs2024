# points d'une planche sup.py -> plan de la quille gauche (a, y)
import sys, json
from lois import *
import sup
def rayon(k, c, dl, dh, L, pts):
    C, _ = sup.camera(k); (uv,), (z,) = sup.ideal(C, [c]); s = C["f"] / z; x0, y0, x1 = uv[0] - dl * s, uv[1] - dh * s, uv[0] + dl * s; q = L / (x1 - x0); P = np.array(pts, float) / q + [x0, y0]; d = np.c_[(P - [C["w"] / 2, C["h"] / 2]) / C["f"], np.ones(len(P))] @ np.array(C["R"]); return np.array(C["pos"]), d
def plan(k, c, dl, dh, L, pts, w):
    o, d = rayon(k, c, dl, dh, L, pts); P0 = E.sur_quille(np.array(-5.0), np.array(-310.0), w); t = ((P0 - o) @ E.N_QUI) / (d @ E.N_QUI); return o + d * t[:, None]
if __name__ == "__main__":
    ar = ("n14", (6.6, -2, -321), 11, 5, 1500); av = ("n14", (7, -8, -298), 16, 7, 1500)
    for nom, v, pts in (("arriere : trait clair", ar, [(320, 522), (500, 460), (700, 385), (850, 330), (1000, 275), (1150, 217), (1270, 168)]), ("arriere : haut du plat", ar, [(320, 533), (500, 475), (700, 403), (850, 350), (1000, 298), (1150, 246), (1300, 193)]), ("arriere : vis", ar, [(403, 458), (590, 375), (765, 320), (935, 268), (1105, 215), (1270, 168)]), ("avant : trait clair", av, [(100, 610), (300, 540), (500, 473), (700, 408), (825, 370)]), ("avant : haut du plat", av, [(100, 615), (500, 478), (900, 350), (1100, 284), (1300, 212), (1440, 162)])):
        P = plan(*v, pts, E.E_QUI + .04); y0, _ = E.pied_quille(list(P[:, 2]), E.E_QUI); print(nom); print("   a", np.round(P[:, 2], 1).tolist(), "\n   y", np.round(P[:, 1], 2).tolist(), "\n   sous le pied", np.round(y0 - P[:, 1], 2).tolist())
