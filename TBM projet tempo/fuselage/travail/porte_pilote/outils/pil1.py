from pts25 import *
print("pret")
o0 = 6.9
for nom, L in (("pli", ((193, 480), (193, 500), (195, 541), (200, 580), (207, 620), (216, 655))), ("limite face", ((320, 630), (280, 641), (240, 653), (222, 658))), ("limite pilier", ((213, 663), (207, 668), (216, 700)))):
    for px in L:
        for d in (-3.0, -3.2, -3.4, -3.6): P, s, e, dd, v = coupe_d((px[0] + o0, px[1]), d, "980"); w = REL(P[None])[4, 0]; print("%-14s px %s d %.1f -> H (%.2f %.2f %.2f) s %.1f e %.2f w %.2f" % (nom, px, d, *P, s, e, w))
# champ D actuel sur le pilier : le long de a, a y donne
for y in (9.0, 10.0, 11.0, 12.5, 14.0, 17.0):
    r = []
    for a in np.arange(-146, -134.9, .75):
        x = np.linspace(16, 26, 501); R_ = REL(np.stack([x, np.full(501, y), np.full(501, a)], 1)); k = int(np.abs(R_[2] - R_[10]).argmin()); r.append("%.1f:%.2f(e%.1f)" % (a, R_[10, k], R_[3, k]))
    print("y", y, " ".join(r))
