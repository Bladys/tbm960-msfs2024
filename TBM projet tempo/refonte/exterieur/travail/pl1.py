from rendu import *
for n, h in (("pb", 470), ("hub", 470), ("karman", 470), ("derive", 900), ("capot", 560)):
    planche([W + "k_%s_nous.png" % n, W + "k_%s_vrai.png" % n], W + "kk_%s.png" % n, h, titres=["NOUS (rendu)", "VRAI TBM 960 N330KT"], col=1 if n in ("pb", "hub", "karman") else 2)
