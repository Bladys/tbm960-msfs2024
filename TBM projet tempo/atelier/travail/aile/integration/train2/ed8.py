import ch, sys, math
import numpy as np
from remplace import fais
# coin avant de la levre de la porte basse : le bord avant du col file droit sous le coin de la porte de jambe, puis un conge de .27 in ; plus de trou noir a la croisee des trois traits
p0 = np.array([50.339, -151.686]); d = np.array([1.0, -.1296]); d /= np.linalg.norm(d); v = p0 + d * (51.32 - p0[0]) / d[0]; e = np.array([0, -1.0]); r = .27
th = math.acos(float(np.clip(d @ e, -1, 1))); t = r * math.tan(th / 2); A = v - d * t; n = np.array([d[1], -d[0]]); C = A + r * n       # centre du conge, du cote interieur (a plus petit)
if (C - v) @ e < 0: C = A - r * n
a0 = math.atan2(*(A - C)[::-1]); k = 9; pts = [C + r * np.array([math.cos(a0 - th * i / k), math.sin(a0 - th * i / k)]) for i in range(k + 1)]
assert abs(pts[-1][0] - 51.32) < 1e-6, pts[-1]
L = [tuple(np.round(q, 3)) for q in pts[::-1]] + [(round(float(p0[0] + .25), 3), round(float(p0[1] - .1296 * .25), 3))]
TXT = ", ".join("(%s, %s)" % (("%.3f" % x).rstrip("0").rstrip("."), ("%.3f" % y).rstrip("0").rstrip(".")) for x, y in L)
print(TXT)
CO = [("(51.309, -152.342), (51.279, -152.285), (51.231, -152.241), (50.488, -151.742), (50.417, -151.705), ", TXT + ", ")]
PU = [("le bord bas de la porte de jambe est blanc jusqu'a sa tranche [M] photo Daher e ; Sirocco pour le trait", "le bord bas de la porte de jambe est blanc jusqu'a sa tranche [M] photo Daher e, sauf au bout arriere, ou une levre de caoutchouc de .055 in continue le trait [E] ; Sirocco pour le trait"),
 ('''    return garde_sens(T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)).T(J_)), garde_sens(''', '''    a = lin(-161.9, -165.93, 5); levre = T.moulure(G.PEAU, np.asarray(G.uv(bas_jambe(a), a, "b"), float), [(-.02, -.022), (.055, -.030), (.055, -.050), (-.02, -.050)], "joint_noir", bord=(1.9, 1.9), **k)
    return garde_sens((T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)) + levre).T(J_)), garde_sens('''),
 ("(42.0, -16.95, -166.7), (35.9, -17.6, -166.95)], .7), .20, 10,", "(42.0, -16.95, -166.7), (35.9, -17.6, -166.95)], .45), .20, 10,"),
]
if __name__ == "__main__": fais({"cotes_aile.py": CO, "pieces_aile_puits.py": PU}, essai="essai" in sys.argv)
