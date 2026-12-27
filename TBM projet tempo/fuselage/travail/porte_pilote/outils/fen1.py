from pts25 import *
print("fente du montant avant : px t980, puis (d : w y a) le long du rayon")
for px in ((519, 531), (520, 540), (516, 553), (513, 565), (510, 575), (507, 584), (504, 592)):
    print(px, end=" ")
    for d in (-1.3, -1.6, -1.9, -2.2, -2.5, -2.8, -3.1):
        P, s, e, dd, v = coupe_d(px, d, "980"); r = REL(P[None])[:, 0]; print("%.1f: %.2f %.2f %.2f |" % (d, r[4], P[1], P[2]), end=" ")
    print()
print("etiquette sous la glace : bande sombre"); 
for px in ((440, 588), (455, 591), (480, 595), (500, 599), (512, 602), (518, 605)):
    print(px, end=" ")
    for d in (-1.6, -2.0, -2.4, -2.6, -2.8, -3.0):
        P, s, e, dd, v = coupe_d(px, d, "980"); r = REL(P[None])[:, 0]; print("%.1f: %.2f %.2f %.2f |" % (d, r[4], P[1], P[2]), end=" ")
    print()
