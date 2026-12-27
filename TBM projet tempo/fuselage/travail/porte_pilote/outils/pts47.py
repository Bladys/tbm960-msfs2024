from pts25 import *
def qv(P): a, y = P[2], P[1]; return (a + 129.2) * .809 - (y - 22.2) * .588, (a + 129.2) * .588 + (y - 22.2) * .809
print("poignee de maintien : (px) d -> q v w")
for n, px in (("fente haut", (402, 302)), ("fente bas", (428, 362)), ("bord haut", (405, 297)), ("bord bas", (441, 381)), ("dessus d", (430, 293)), ("dessus dd", (455, 290)), ("dessous d", (455, 383)), ("dessous dd", (485, 373)), ("verre haut", (380, 300)), ("verre bas", (422, 380))):
    for d in (-1.3, -1.6, -1.85, -2.1, -2.5, -3.0):
        P, s, e, dd, v = coupe_d(px, d, "980"); r = REL(P[None])[:, 0]; print("%-12s d %5.2f  q %5.2f v %5.2f  w %5.2f  x %.2f D %.2f" % (n, d, *qv(P), r[4], P[0], r[10]))
