"""Reperes le long du nouvel axe Q (C2N, Z2N) : anneaux relus sur 906 et 874, vis en T recalees."""
from inverse2 import *
QA = PA._q2(); CA, ZA, YA = QA[:3, 3], QA[:3, 2], QA[:3, 1]
C2N = np.array((18.414, 2.421, -3.85 - 49.67)); Z2N = norme((.2735, .2360, -.9325)); QN = repere(C2N, Z2N, norme((-.97, -.03, -.24))); YN = QN[:3, 1]
if __name__ == "__main__":
    print("X", np.round(QN[:3, 0], 4), "Y", np.round(YN, 4), "Z", np.round(Z2N, 4))
    L_ = [("levre boule", 1.17, {"906": -8.06, "874": -8.42}), ("V debut", 1.15, {"906": -7.92, "874": -8.27}), ("V fin", 1.17, {"906": -6.75, "874": -7.0}), ("levres fin", 1.10, {"906": -6.0, "874": -6.4}), ("anneau clair", 1.11, {"906": -5.88, "874": -6.25}), ("bride avant", 1.07, {"906": -3.6, "874": -3.98}), ("anneau debut", 1.15, {"906": 8.30, "874": 7.78}), ("anneau fin", 1.15, {"906": 8.45, "874": 8.08}), ("collerette", 1.03, {"906": 8.62, "874": 8.24}), ("soudure", .81, {"906": 9.12, "874": 8.9})]
    for nom, R, d in L_:
        k = {v: vraipx(v, C2N, Z2N, bandepix(v, CA, ZA, t, 0), R, t - .8, t + 3.5) for v, t in d.items()}; print("%-14s" % nom, {v: (round(float(a), 2), round(float(b), 2)) for v, (a, b) in k.items()}, "moyenne %.2f" % np.mean([a for a, b in k.values()]))
    LV = [("goujon bossage bas", .545, {"906": 2.00, "874": 1.90}), ("V debut", .84, {"906": 2.33, "874": 2.27}), ("V fin", .84, {"906": 3.20, "874": 3.08}), ("barillet debut", .83, {"906": 3.90, "874": 3.80}), ("noir debut", .87, {"906": 4.72, "874": 4.65}), ("levre", .57, {"906": 5.30, "874": 5.20})]
    for nom, R, d in LV:                                                                  # lus sur rvn.jpg (nouvel axe vertical) a r = 0
        k = {v: vraipx(v, C2N, -YN, bandepix(v, C2N, -YN, t, 0), R, t - .8, t + 1.5) for v, t in d.items()}; print("%-18s" % nom, {v: (round(float(a), 2), round(float(b), 2)) for v, (a, b) in k.items()}, "moyenne %.2f" % np.mean([a for a, b in k.values()]))
    px = lambda v, P0, ax, o: ("px", *bandepix(v, P0, ax, *o))
    cale("gros V", C2N, Z2N, {"bas": {"906": px("906", CA, ZA, (7.75, -.13)), "874": px("874", CA, ZA, (7.18, -.133))}, "haut": {"906": px("906", CA, ZA, (7.72, .286)), "874": px("874", CA, ZA, (7.14, .305))}, "rondelles": {"906": px("906", CA, ZA, (7.93, .976)), "874": px("874", CA, ZA, (7.5, .995))}, "filet": {"906": ("px", 1499.9, 405.9), "874": ("px", 1000.8, 515.8)}}, (0, 1.36, 9.0))
    cale("V rotule 2", C2N, Z2N, {"tete": {"906": px("906", CA, ZA, (-5.58, 1.158)), "874": px("874", CA, ZA, (-5.74, 1.237))}, "ecrou": {"906": px("906", CA, ZA, (-6.79, 1.226)), "874": px("874", CA, ZA, (-6.95, 1.41))}, "bout": {"906": px("906", CA, ZA, (-7.92, 1.316)), "874": px("874", CA, ZA, (-8.37, 1.437))}}, (0, 1.4, -6.3))
    cale("V vertical", C2N, -YN, {"arriere": {v: px(v, CA, -YA, o) for v, o in {"906": (2.72, -.187), "874": (2.62, -.317), "877": (2.6, -.28), "873": (2.72, -.38), "854": (2.6, -.28)}.items()}, "avant": {v: px(v, CA, -YA, o) for v, o in {"906": (2.72, -.71), "874": (2.62, -.76), "877": (2.6, -.78), "873": (2.72, -.80), "854": (2.6, -.80)}.items()}}, (0, 1.0, 2.68))
