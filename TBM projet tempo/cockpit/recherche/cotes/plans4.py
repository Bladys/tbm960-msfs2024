from plans import *
from levre import epi
X = {k: H(v)[0] for k, v in w["pts"].items()}
# plans du pylone dans H : z(y,a)
def droite2(noms): P = np.array([X[n] for n in noms]); A = np.c_[P[:, 2], np.ones(len(P))]; k = np.linalg.lstsq(A, P[:, 1], rcond=None)[0]; return k, P[:, 1] - A @ k
k1, r1 = droite2(["py_vb_d", "py_at_hd", "py_at_hg", "py_atd", "py_atg", "py_pl_bd"]); k2, r2 = droite2(["py_pl_hg", "py_pl_hd", "py_pl_bd", "py_vh_d", "py_vh_g"])
print("dessus : y = %.3f + %.4f (a+120) , pente %.1f deg ; ecarts" % (k1[1] - 120 * k1[0], k1[0], np.degrees(np.arctan(k1[0]))), r1.round(3)); print("facade avant : y = %.3f + %.3f (a+116), pente %.1f deg ; ecarts" % (k2[1] - 116 * k2[0], k2[0], np.degrees(np.arctan(k2[0]))), r2.round(3))
ac = (k2[1] - k1[1]) / (k1[0] - k2[0]); print("pli : a %.2f y %.2f" % (ac, k1[0] * ac + k1[1]))
def surP(k, h=0.):
    """plan H y = k0 a + k1, decale de h vers le haut, donne en point/normale dans P"""
    n = np.array([0, 1, -k[0]]); n /= np.linalg.norm(n); p = np.array([0, k[0] * -120 + k[1], -120.]) + h * n; q = Pinv([p, p + n]); return q[0], q[1] - q[0]
K = dict(dessus=k1, avant=k2)
def g(crop, u, v, pl, h=0.): im, q = lu(crop, u, v); return H(sur_plan(CAMS[im], [q], *surP(K[pl], h)))[0]
def ecrit(L, h=0.):
    for n, lec in L:
        o = []
        for c, u, v, pl in lec: p = g(c, u, v, pl, h); o.append("%s x %6.2f y %5.2f a %8.2f" % (CR[c][0], *p))
        print("%-22s" % n, " | ".join(o))
if __name__ == "__main__":
    print("--- marques sur la bande de la manette (relevee de ~.15)")
    ecrit([("MAX g haut", [("s8", 578, 298, "dessus")]), ("MAX g bas", [("s8", 571, 322, "dessus")]), ("MAX d haut", [("s8", 845, 306, "dessus")]), ("MAX d bas", [("s8", 841, 330, "dessus")]), ("IDLE g haut", [("s8", 546, 478, "dessus")]), ("IDLE g bas", [("s8", 543, 508, "dessus"), ("s7", 619, 515, "dessus")]), ("IDLE d haut", [("s8", 827, 486, "dessus")]), ("IDLE d bas", [("s8", 825, 517, "dessus"), ("s7", 858, 517, "dessus")]), ("REV g", [("s8", 520, 776, "dessus"), ("s7", 612, 754, "dessus")]), ("REV d", [("s8", 810, 786, "dessus"), ("s7", 864, 757, "dessus")]),
      ("fente ht g", [("s8", 620, 293, "dessus")]), ("fente ht d", [("s8", 808, 300, "dessus")]), ("fente bas g", [("s8", 552, 860, "dessus"), ("s7", 643, 830, "dessus")]), ("fente bas d", [("s8", 772, 862, "dessus"), ("s7", 831, 830, "dessus")]), ("fente fond", [("s8", 662, 891, "dessus"), ("s7", 737, 857, "dessus")]), ("cadre ht g", [("s8", 530, 275, "dessus")]), ("cadre ht d", [("s8", 903, 292, "dessus")]), ("cadre bas g", [("s8", 463, 880, "dessus"), ("s7", 565, 865, "dessus")]), ("cadre bas d", [("s8", 858, 893, "dessus"), ("s7", 913, 868, "dessus")]), ("tige au ras", [("s7", 737, 640, "dessus")])], .15)
    print("--- dessus")
    ecrit([("fente roue ht d", [("s8", 288, 78, "avant"), ("s7", 376, 184, "avant")]), ("fente roue ht g", [("s8", 210, 78, "avant"), ("s7", 312, 184, "avant")]), ("fente roue bas d", [("s8", 206, 617, "dessus"), ("s7", 324, 632, "dessus")]), ("fente roue bas g", [("s8", 160, 617, "dessus"), ("s7", 258, 632, "dessus")]), ("NOSE DOWN", [("s8", 317, 341, "dessus"), ("s7", 405, 399, "dessus")]), ("NOSE UP", [("s8", 294, 484, "dessus"), ("s7", 392, 519, "dessus")]),
      ("AIL TRIM cadre hg", [("s8", 212, 712, "dessus"), ("s7", 332, 714, "dessus")]), ("AIL TRIM cadre bd", [("s8", 432, 818, "dessus"), ("s7", 530, 805, "dessus")]), ("AIL TRIM ouv hg", [("s8", 229, 727, "dessus"), ("s7", 347, 735, "dessus")]), ("AIL TRIM ouv bd", [("s8", 421, 807, "dessus"), ("s7", 519, 796, "dessus")]), ("AIL TRIM levier", [("s8", 321, 770, "dessus"), ("s7", 430, 765, "dessus")]),
      ("FLAPS UP", [("s8", 1028, 576, "dessus"), ("s7", 1023, 579, "dessus")]), ("FLAPS TO", [("s8", 1026, 650, "dessus"), ("s7", 1028, 642, "dessus")]), ("FLAPS LDG", [("s8", 1023, 727, "dessus"), ("s7", 1034, 709, "dessus")]), ("FLAPS texte", [("s8", 1073, 772, "dessus"), ("s7", 1083, 748, "dessus")]),
      ("GND F cadre hg", [("s7", 509, 137, "avant")]), ("GND F cadre bg", [("s8", 450, 180, "avant"), ("s7", 511, 262, "avant")]), ("GND F inter hg", [("s7", 525, 140, "avant")]), ("GND F inter bd", [("s7", 625, 248, "avant"), ("s8", 555, 170, "avant")]), ("GND F texte", [("s7", 573, 116, "avant")]),
      ("coin ht g", [("s7", 300, 95, "avant")]), ("coin ht d", [("s7", 1185, 95, "avant")]), ("pli g", [("s7", 283, 296, "avant")]), ("pli d", [("s7", 1201, 296, "avant")]), ("bord d a mi", [("s7", 1235, 560, "dessus")]), ("bord g a mi", [("s7", 236, 560, "dessus")]), ("bord d", [("s7", 1250, 680, "dessus")]), ("bord g", [("s7", 225, 680, "dessus")]), ("levre ar milieu", [("s7", 737, 905, "dessus"), ("s8", 640, 925, "dessus")]), ("levre ar g", [("s7", 370, 878, "dessus")]), ("levre ar d", [("s7", 1100, 880, "dessus")])])
