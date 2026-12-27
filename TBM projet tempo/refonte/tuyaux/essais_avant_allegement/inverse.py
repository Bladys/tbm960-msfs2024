"""Abscisse vraie d'une arete circulaire de rayon R lue a r = r0 sur la bande redressee (face proche)."""
from vis_t import *
from scipy.optimize import brentq
def lu(vue, P0, ax, t, R, r0=0.0):
    """abscisse apparente, a la hauteur r0, de l'arete (t, R) cote proche"""
    ax = norme(ax); c = P0 + ax * t; n = nv(vue, c, ax); w = np.cross(ax, n); oe = S2H(mire.oeil(vue)[None])[0]; w = w if w @ (oe - c) > 0 else -w; f = lambda s: 0
    A = np.linspace(-math.pi / 2, math.pi / 2, 181); P = c + R * (np.sin(A)[:, None] * n + np.cos(A)[:, None] * w); q = pix(vue, H2S(P))[0]
    T_ = np.linspace(t - 3.2, t + 3.2, 129); C_ = np.array([bandepix(vue, P0, ax, u, r0) for u in T_])            # la ligne r = r0 de la bande, en pixels
    d = np.linalg.norm(q[:, None] - C_[None], axis=2); i, j = np.unravel_index(np.argmin(d), d.shape); return T_[j] + 0.0
def vrai(vue, P0, ax, ta, R, r0=0.0):
    t = ta
    for _ in range(4): t += ta - lu(vue, P0, ax, t, R, r0)
    return t
if __name__ == "__main__":
    print("rotule 1");
    for nom, R, d in (("V bas, bord", 1.0, {"906": 1.58, "874": 1.57}), ("gorge", .75, {"906": 2.10, "874": 2.03}), ("epaule", .95, {"906": 2.55, "874": 2.50}), ("levre avant", .93, {"906": 4.03, "874": 3.97}), ("levre arriere", .93, {"906": 4.23, "874": 4.18}), ("V haut debut", 1.05, {"906": -3.62, "874": -3.54}), ("V haut fin", 1.05, {"906": -2.8, "874": -2.74}), ("bride haute fin", .88, {"874": -2.28})):
        print("  %-16s R %.2f " % (nom, R), {v: round(vrai(v, PA.C1, PA.D1, t, R), 2) for v, t in d.items()})
    print("Q avant")
    for nom, R, d in (("fin de levre boule", 1.17, {"906": -8.06, "874": -8.42}), ("V debut", 1.15, {"906": -7.92, "874": -8.27}), ("V fin", 1.17, {"906": -6.75, "874": -7.0}), ("levres fin", 1.10, {"906": -6.0, "874": -6.4}), ("anneau clair", 1.11, {"906": -5.88, "874": -6.25}), ("vanne", 1.07, {"906": -3.6, "874": -3.98})):
        print("  %-16s R %.2f " % (nom, R), {v: round(vrai(v, C2, Z, t, R), 2) for v, t in d.items()})
    print("Q arriere")
    for nom, R, d in (("anneau debut", 1.15, {"906": 8.30, "874": 7.78}), ("anneau fin", 1.15, {"906": 8.45, "874": 8.08}), ("collerette tube", 1.03, {"906": 8.62, "874": 8.24}), ("soudure doree", .81, {"906": 9.12, "874": 8.9})):
        print("  %-16s R %.2f " % (nom, R), {v: round(vrai(v, C2, Z, t, R), 2) for v, t in d.items()})
    print("ligne basse")
    for nom, R, d in (("manchon avant", .60, {"906": .43, "874": .55, "876": .42}), ("manchon fin", .60, {"906": 1.45, "874": 1.57, "876": 1.42}), ("V1 debut", .70, {"906": 2.33, "874": 2.5, "876": 2.33}), ("V1 fin (boucles)", .85, {"906": 3.45, "874": 3.5}), ("gorge doree", .87, {"906": 4.42, "874": 4.62, "876": 4.45}), ("gorge 2", .88, {"906": 5.55, "874": 5.68, "876": 5.42}), ("fin barillet", .85, {"906": 5.93, "874": 6.05}), ("V2 debut", .70, {"906": 6.64, "874": 6.8, "876": 6.62})):
        print("  %-16s R %.2f " % (nom, R), {v: round(vrai(v, b0, B, t, R), 2) for v, t in d.items()})
    print("verticale")
    for nom, R, d in (("bossage bas", .53, {"906": 1.95, "874": 1.86, "877": 1.82}), ("V debut", .87, {"906": 2.30, "874": 2.22, "877": 2.15}), ("V fin", .87, {"906": 3.15, "874": 3.05, "877": 2.98}), ("barillet debut", .80, {"906": 3.87, "874": 3.73, "877": 3.67}), ("bande noire", .86, {"906": 4.65, "874": 4.52, "877": 4.5}), ("levre fin", .56, {"906": 5.25, "874": 5.13, "877": 5.05})):
        print("  %-16s R %.2f " % (nom, R), {v: round(vrai(v, C2, -Y, t, R), 2) for v, t in d.items()})
