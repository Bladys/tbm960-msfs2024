"""Abscisse de l'arete circulaire (axe quelconque, rayon R) dont le bord proche passe par un pixel donne."""
from vis_t import *
def ring(vue, P0, ax, t, R, n_=181):
    ax = norme(ax); c = P0 + ax * t; n = nv(vue, c, ax); w = np.cross(ax, n); oe = S2H(mire.oeil(vue)[None])[0]; w = w if w @ (oe - c) > 0 else -w; A = np.linspace(-math.pi / 2, math.pi / 2, n_); return pix(vue, H2S(c + R * (np.sin(A)[:, None] * n + np.cos(A)[:, None] * w)))[0]
def vraipx(vue, P0, ax, p, R, t0, t1):
    T_ = np.arange(t0, t1, .02); D = [np.linalg.norm(ring(vue, P0, ax, t, R) - p, axis=1).min() for t in T_]; i = int(np.argmin(D)); return T_[i], D[i]
if __name__ == "__main__":
    A0 = PA.C1 + PA.D1; Dn = norme(PA.D1 * 2.2 + np.array((-.148, -.104, .017)))
    for nom, R, d in (("V bas, bord", 1.0, {"906": 1.58, "874": 1.57}), ("gorge", .75, {"906": 2.10, "874": 2.03}), ("epaule", .95, {"906": 2.55, "874": 2.50}), ("levre avant", .93, {"906": 4.03, "874": 3.97}), ("levre arriere", .93, {"906": 4.23, "874": 4.18})):
        print("%-14s" % nom, {v: tuple(np.round((1 + vraipx(v, A0, Dn, bandepix(v, PA.C1, PA.D1, t, 0), R, 0, 5)[0], vraipx(v, A0, Dn, bandepix(v, PA.C1, PA.D1, t, 0), R, 0, 5)[1]), 2)) for v, t in d.items()})
