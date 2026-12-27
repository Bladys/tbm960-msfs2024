from e3 import n_, dec
from redresse import *
Q = PA._q2(); C2, Z = Q[:3, 3], Q[:3, 2]; y = Q[:3, 1]; b0, b1 = PA._bas(47.2), PA._bas(37.4); B = norme(b1 - b0)
for nom, c, ax in (("ligne basse", b0 + B * 4.5, B), ("verticale", C2 - y * 4, -y), ("rotule1", PA.C1 + PA.D1 * 2, PA.D1), ("Q avant", C2 - Z * 7, Z), ("Q arriere", C2 + Z * 9, Z)):
    print(nom, "axe", np.round(ax, 2)); N = {v: n_(v, c, ax) for v in ("906", "874", "877", "854", "846", "873")}
    for v in N: print("   ", v, np.round(N[v], 3), "angle avec 906 : %.1f" % np.degrees(np.arccos(np.clip(N[v] @ N["906"], -1, 1))), "px/in", np.round(pix(v, H2S(np.array([c, c + N[v]])))[0][1] - pix(v, H2S(np.array([c, c + N[v]])))[0][0], 1), "pix", np.round(pix(v, H2S(c[None]))[0][0]))
