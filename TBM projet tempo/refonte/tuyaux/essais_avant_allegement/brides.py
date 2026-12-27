"""Brides de la vanne horizontale : place des quatre oreilles d'apres cinq vues."""
from atelier import *
import pieces_alentour as PA
from scipy.optimize import least_squares
Q = PA._q2(); L = lambda *p: PA._l(Q, *p)
def fit(nom, obs, r0=1.5, t0=0.0, t1=None):
    """obs : {angle de base (45, -45, 135, -135) dans le repere vu de l'arriere, outboard = -x : {vue: px}}"""
    K = [(a, v, np.array(q, float)) for a, d in obs.items() for v, q in d.items()]
    def P(x, a): an = math.radians(a) + x[0]; return L(x[3] - x[1] * math.cos(an), x[4] + x[1] * math.sin(an), x[2])
    def f(x): return np.r_[np.concatenate([(pix(v, H2S(P(x, a)[None]))[0][0] - q) / 65 for a, v, q in K]), .3 * x[3:5]]
    s = least_squares(f, [0, r0, t0, 0, 0], loss="soft_l1", f_scale=.1); r = f(s.x)[:-2].reshape(-1, 2); print("%s : rotation %.1f deg, rayon %.2f, t %.2f, centre (%.2f, %.2f)" % (nom, math.degrees(s.x[0]), *s.x[1:])); [print("   ", a, v, np.round(e, 2)) for (a, v, _), e in zip(K, r)]; return s.x
if __name__ == "__main__":
    fit("avant", {45: {"906": (868.1, 655.3), "874": (614.7, 678.8), "877": (343, 823), "873": (503.6, 569), "854": (790, 1052.4)}, -45: {"906": (898.3, 801.1), "874": (625.6, 798), "877": (349, 943), "873": (508.5, 686), "854": (802.6, 1151.5)}}, t0=-2.0)
    fit("arriere", {45: {"906": (1016.6, 616.3), "874": (702.6, 654.2), "877": (427, 787), "873": (573, 564), "854": (842.4, 1015.3)}, -45: {"906": (1045.2, 771.5), "874": (715.1, 782.3), "877": (434, 914), "873": (579, 689), "854": (857.6, 1121.2)}, 135: {"873": (680, 557)}, -135: {"873": (689, 683), "877": (541, 915)}})
