from volant import *
print("=========== divers")
for n, a, b, cd, ce in (("USB cadre bd", (1035, 618), (580, 437), "x2", "u1"), ("USB cadre bg", (870, 612), (165, 465), "x2", "u1"), ("USB port", (985, 606), (437, 412), "x2", "u1"), ("prise LEMO", (938, 893), (225, 640), "m3", "u1"), ("bouche d'air droite", (456, 320), (787, 925), "u3", "m2"), ("boule train (A x E)", (1395, 628), (735, 530), "m4", "u4")):
    q, e = t(a, b, cd, ce); print("%-22s x %6.2f y %6.2f a %8.2f  ecart %.2f" % (n, *q, e))
# bord bas de la planche : ligne D, plan du bas prolonge
for n, c, uv in (("bord bas plaques, D g", "x2", (700, 571)), ("levre du bas, D", "x2", (700, 592)), ("bas GTC", "x3", (300, 487)), ("bord g plaques haut", "x1", (50, 88)), ("bord g plaques bas", "x1", (170, 948)), ("plaque deice bd", "x1", (1265, 885)), ("plaque hour hd", "x1", (1140, 205)), ("plaque deice hg", "x1", (92, 372)), ("volant g plaque hg", "x1", (1150, 215)), ("E levre g", "x1", (125, 985))): p = H(lit(c, *uv, "bas"))[0]; P = Pinv(p)[0]; print("%-24s x %6.2f yP %6.2f yH %6.2f a %8.2f" % (n, p[0], P[1], p[1], p[2]))
print("-- plaques du bas (D, plan bas)")
for n, c, b in (("plaque HOUR METER", "x1", (72, 100, 1158, 415)),): pass
from plans3 import r
