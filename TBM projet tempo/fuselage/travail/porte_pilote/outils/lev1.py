from relief_test import *
from cam980 import r980, p980
from cam330 import r330, p330
from camhls import rhls, phls
from scipy.optimize import least_squares
np.set_printoptions(precision=2, suppress=True)
def surx(rr, px, fx):
    """point du rayon ou x = fx(a)"""
    o, d = rr(np.array(px, float)); d = d[0] if d.ndim > 1 else d; t = np.arange(20, 260, .02); P = o + t[:, None] * d; ok = (P[:, 1] > -14) & (P[:, 1] < 30) & (P[:, 2] > -150) & (P[:, 2] < -110); P = P[ok]; g = P[:, 0] - fx(P[:, 2]); i = np.nonzero(g[:-1] * g[1:] <= 0)[0]
    return P[i[0]] if len(i) else np.full(3, np.nan)
def sury(rr, px, fy):
    o, d = rr(np.array(px, float)); d = d[0] if d.ndim > 1 else d; t = np.arange(20, 260, .02); P = o + t[:, None] * d; ok = (P[:, 0] > 17) & (P[:, 0] < 26.5) & (P[:, 2] > -150) & (P[:, 2] < -110); P = P[ok]
    if not len(P): return np.full(3, np.nan)
    g = P[:, 1] - fy(P[:, 2]); i = np.nonzero(g[:-1] * g[1:] <= 0)[0]
    return P[i[0]] if len(i) else np.full(3, np.nan)
if __name__ == "__main__":
    fx = x_fond
    print("sur le fond du creux, vu de hls : arcs"); 
    for n, L in (("PULL", [(660, 632), (690, 600), (740, 587), (770, 600), (795, 660), (690, 632), (740, 608), (775, 660)]), ("HOLD", [(803, 676), (838, 622), (888, 596), (925, 620), (938, 655), (828, 686), (850, 645), (888, 624), (912, 635), (925, 662)]), ("bouton", [(861, 686), (861, 653), (861, 717), (845, 690), (878, 682)]), ("bague", [(872, 695), (873, 644), (870, 748), (826, 720), (915, 665)]), ("rosace", [(440, 853), (490, 853), (380, 985), (430, 985)])):
        print(n, *["(%.2f %.2f %.2f)" % tuple(surx(rhls, p, fx)) for p in L])
    print("vu de t980")
    for n, L in (("PULL", [(425, 655), (450, 640), (468, 668), (452, 660), (460, 684)]), ("HOLD", [(455, 715), (463, 690), (478, 668), (495, 690), (499, 712), (470, 700), (478, 686), (490, 710)]), ("bague vent", [(572, 702)]), ("pivot", [(372, 752)]), ("fente", [(329, 785), (329, 805)])):
        print(n, *["(%.2f %.2f %.2f)" % tuple(surx(r980, p, fx)) for p in L])
    print("ligne de couture de l'accoudoir t980 : y = YT"); fy = lambda a: pch(a, YT)
    for p in [(340, 878), (370, 858), (400, 838), (420, 818), (440, 800), (460, 782), (480, 765), (500, 757), (520, 760), (535, 766), (550, 772), (575, 773), (590, 763), (600, 755), (612, 740)]: print(p, "(%.2f %.2f %.2f)" % tuple(sury(r980, p, fy)))
    print("ligne de couture exterieure hls");
    for p in [(900, 868), (950, 846), (1000, 833), (1050, 825), (1100, 808), (1150, 780), (1200, 742), (1250, 690)]: print(p, "(%.2f %.2f %.2f)" % tuple(sury(rhls, p, fy)))
    print("ligne interieure (creux) hls");
    for p in [(700, 845), (800, 818), (900, 800), (950, 772), (1000, 735), (1040, 700)]: print(p, "(%.2f %.2f %.2f)" % tuple(sury(rhls, p, fy)))
    print("arete accoudoir n330 : (0,855)(100,890)(200,870)(300,845)(420,825)")
    for p in [(0, 855), (50, 878), (100, 890), (150, 883), (200, 870), (300, 845), (420, 825)]: print(p, "(%.2f %.2f %.2f)" % tuple(sury(r330, p, fy)))
