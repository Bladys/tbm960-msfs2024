"""Releve les coutures dans les photos redressees : profils horizontaux moyennes, minimum local le plus sombre."""
import sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
from redresse import *
def cherche(ph, c, s0, s1, ys, R=40, dy=.6):
    out = []
    for y in ys:
        o, S, Y = redresse(ph, c, s0, s1, y - dy, y + dy, R); g = o.mean(2); g = np.median(g, 0); f = ND.gaussian_filter1d(g, 12); d = ND.gaussian_filter1d(g, 1.2) - f; i = int(np.argmin(d)); out.append((y, round(float(S[i]), 2), round(float(d[i]), 1)))
    return out
if __name__ == "__main__":
    for ph, c, a, b in (("fhahf554", 1, 30.6, 32.9), ("n330kt", 1, 30.8, 33.4), ("n960dh", 1, 30.8, 33.4), ("n961pg", -1, 32.6, 35.4)):
        print(ph, "avant", [q[:2] for q in cherche(ph, c, a, b, (-14, -11, -8.8, -4, -1.5, .5, 6, 8, 9.2, 11, 12, 12.8))])
    for ph, c in (("fhahf554", 1), ("n330kt", 1), ("n960dh", 1), ("n961pg", -1)):
        print(ph, "arriere", [q[:2] for q in cherche(ph, c, 68.6, 71.2, (-5.2, -3, -1, 1, 3, 6, 8, 10, 11.5))])
    # cretes : station vue la ou la couture droite de N961PG coupe la silhouette
    for x in (1, 3.35, 5, 7):
        s = np.linspace(31, 36, 11); q = proj("n961pg", np.array([PC.pt(a, PC.abscisse(a, x=x), -1) for a in s])); print("x", x, "s au px 4796 :", round(float(np.interp(4796, q[::-1, 0] if q[0, 0] > q[-1, 0] else q[:, 0], s[::-1] if q[0, 0] > q[-1, 0] else s)), 2), "y px", q[5].round(1))
