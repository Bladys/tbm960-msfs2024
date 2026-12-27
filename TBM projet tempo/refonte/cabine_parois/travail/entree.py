import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from bords_panneau import *
def r1(ph, uv): o, D = rayon(PHO[ph][1], np.array([uv], float) * ech(ph)); return o, D[0] / np.linalg.norm(D[0])
def croise(p1, u1, p2, u2):
    o1, d1 = r1(p1, u1); o2, d2 = r1(p2, u2); w = o1 - o2; a, b, c = d1 @ d1, d1 @ d2, d2 @ d2; d, e = d1 @ w, d2 @ w; D = a * c - b * b; t, s = (b * e - c * d) / D, (a * e - b * d) / D; A, B = o1 + t * d1, o2 + s * d2; return np.round(.5 * (A + B), 2).tolist(), round(float(np.linalg.norm(A - B)), 2)
for n, u1, u2 in (("creux G", (668, 823), (232, 368)), ("creux D", (972, 816), (548, 470)), ("creux G bout ext", (640, 822), (188, 367)), ("creux G bout int", (697, 816), (276, 371)), ("creux D ext", (1005, 813), (580, 479)), ("creux D int", (945, 812), (515, 467)), ("grille", (821, 810), (403, 421)), ("grille G", (760, 815), (335, 402)), ("grille D", (882, 810), (470, 440)), ("boitier", (823, 830), (370, 434)),
                  ("plafonnier G", (654, 767), (354, 334)), ("plafonnier D", (983, 758), (630, 439)), ("bouche poste D", (932, 859), (426, 491)), ("fente 1", (786, 852.5), (270, 436)), ("fente 2", (791, 862), (247, 445.5)), ("bouche 1 G", (547, 606), (563, 253)), ("bouche 1 D", (1072, 595), (825, 395)), ("fente av", (826, 30), (975, 239))):
    print(n, *croise("01", u1, "02", u2))
