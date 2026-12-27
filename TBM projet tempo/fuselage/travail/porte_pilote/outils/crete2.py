from relief_test import *
from cam980 import r980, p980
from cam330 import r330, p330
np.set_printoptions(precision=2, suppress=True)
def ray(rr, px, dd):
    o, d = rr(px); d = d[0]; t = np.arange(40, 260, .04); P = o + t[:, None] * d; ok = (P[:, 0] > 14.2) & (P[:, 0] < 27) & (P[:, 1] > -14.5) & (P[:, 1] < 30) & (P[:, 2] > -148.5) & (P[:, 2] < -112.7); P = P[ok]; r = REL(P); s = ""
    for D in dd:
        i = np.nonzero((r[2][:-1] - D) * (r[2][1:] - D) <= 0)[0]
        s += "  %4.1f        -             " % D if not len(i) else "  %4.1f e%5.2f w%5.2f s%5.1f y%5.1f" % (D, r[3][i[0]], r[4][i[0]], abscisse(P[i[0]])[0], P[i[0], 1])
    return s
print("coin haut arriere (t9h)")
for q in [(380, 560), (378, 420), (385, 330), (400, 250), (440, 150), (480, 105)]: print(q, ray(r980, (q[0] / 2.2 + 20, q[1] / 2.2 + 10), (-1.5, -2, -2.5, -3, -3.5)))
print("n330 : crete avant (px ml_pil) : bord clair/noir du montant avant")
for q in [(505, 280), (535, 330), (548, 380), (555, 440), (558, 500), (558, 560), (570, 620), (580, 700), (590, 765)]: print(q, "base du chant ", ray(r330, q, (-.75, -1.3, -1.8, -2.5, -3.2)))
for q in [(505, 340), (512, 400), (515, 460), (515, 540), (512, 600), (505, 660), (507, 700), (510, 770), (518, 880), (525, 960)]: print(q, "arete vue ", ray(r330, q, (-2.5, -3, -3.5, -4, -4.5, -5)))
print("n330 : panneau avant bas"); 
for q in [(552, 960), (575, 1100), (595, 1250), (597, 1330), (580, 1400), (530, 1440)]: print(q, ray(r330, q, (-.75, -1.3, -1.8, -2.5, -3.0, -3.5)))
