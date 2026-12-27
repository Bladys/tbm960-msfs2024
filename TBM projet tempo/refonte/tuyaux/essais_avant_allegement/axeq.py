"""Axe de la vanne horizontale corrige : verification des aretes rondes sur quatre vues."""
from inverse2 import *
Q0 = PA._q2(); X2_, Y2_, Z2_ = Q0[:3, 0], Q0[:3, 1], Q0[:3, 2]; Cn = PA.C2 + X2_ * .411 + Y2_ * .07; Zn = norme(Z2_ - X2_ * .037)
print("C2 nouveau (x, y, s)", np.round(H2S(Cn[None])[0], 2), "Z2 nouveau", np.round(Zn, 4))
if __name__ == "__main__":
    # aretes lues sur les anciennes bandes (axe d'origine) a r = 0
    L_ = [("levre boule", 1.17, {"906": -8.06, "874": -8.42}), ("V debut", 1.15, {"906": -7.92, "874": -8.27}), ("V fin", 1.17, {"906": -6.75, "874": -7.0}), ("levres fin", 1.10, {"906": -6.0, "874": -6.4}), ("anneau clair", 1.11, {"906": -5.88, "874": -6.25}), ("bride avant", 1.07, {"906": -3.6, "874": -3.98}), ("anneau debut", 1.15, {"906": 8.30, "874": 7.78}), ("anneau fin", 1.15, {"906": 8.45, "874": 8.08}), ("collerette", 1.03, {"906": 8.62, "874": 8.24}), ("soudure", .81, {"906": 9.12, "874": 8.9})]
    for nom, R, d in L_: print("%-14s" % nom, {v: tuple(np.round(vraipx(v, Cn, Zn, bandepix(v, PA.C2, Z2_, t, 0), R, t - .5, t + 3), 2)) for v, t in d.items()})
