# decalage le long de l'axe d'un point de la face avant (r = 0) d'un cylindre de rayon R : k = decalage / R ; et pixels par pouce
from atelier import *
import pieces_alentour as PA
Q = PA._q2(); C2, Z, Y = Q[:3, 3], Q[:3, 2], Q[:3, 1]; b0, b1 = PA._bas(47.2), PA._bas(37.4)
for nom, P0, ax, ts in (("Q", C2, Z, (-9, -7, -5, -3, 0, 3, 6, 9)), ("C1", PA.C1, PA.D1, (-4, 0, 3, 5)), ("vert", C2, -Y, (1, 3, 5)), ("bas", b0, b1 - b0, (0, 4, 8))):
    ax = norme(ax)
    for vue in ("906", "874", "877", "854", "846", "865d"):
        L = []
        for t in ts:
            c = np.asarray(P0) + ax * t; cs = H2S(c[None])[0]; v = cs - mire.oeil(vue); dist = np.linalg.norm(v); v = np.array([v[0], v[1], -v[2]]); v = norme(v); al = v @ ax; per = norme(v - al * ax); k = al / math.sqrt(1 - al * al)
            # le point de la face avant r=0 est c - per*R ; il se projette sur l'axe en t - k R environ
            n = norme(np.cross(ax, v)); q = pix(vue, H2S(np.array([c - n * .5, c + n * .5])))[0]; L.append("%g: k %+.2f  %3.0f px/in" % (t, -k, np.linalg.norm(q[1] - q[0])))
        print(nom, vue, " | ".join(L))
