from atelier import *
import pieces_alentour as PA
from mire import mire as M_, cercle
Q = PA._q2(); C2, Z, Y, X = Q[:3, 3], Q[:3, 2], Q[:3, 1], Q[:3, 0]
def cer(P0, ax, t, R, dy=0.0, dx=0.0):
    c = np.asarray(P0) + norme(ax) * t + Y * dy + X * dx; M = repere(c, ax); a = np.linspace(0, 2 * np.pi, 73); return H2S(np.array([(M @ np.array([R * math.cos(u), R * math.sin(u), 0, 1]))[:3] for u in a]))
if __name__ == "__main__":
    col = ["#ff3030", "#ff9900", "#ffff00", "#30ff30", "#00ffff", "#4080ff", "#ff40ff"]
    for v, b, z in (("906", (560, 540, 1010, 960), 3.0), ("874", (430, 680, 830, 1000), 3.4)):
        T_ = [(cer(C2, Z, t, 1.15), col[i % 7], 1) for i, t in enumerate(np.arange(-7.5, -4.4, .5))] + [(cer(C2, Z, -8, 1.25), "white", 1), (cer(C2, Z, -3.0, 1.05), "white", 1)]
        print(M_(v, REF + "cer_%s.png" % v, T_, b, z, .75))
