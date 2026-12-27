# -*- coding: utf-8 -*-
"""Tableau d'une tranche de releve : python tranche.py <csv> <t debut> <t fin> <pas s> col,col,...   (t compte depuis le debut du fichier)"""
import sys, numpy as np
sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0]); import analyse_sol as a
av, d = a.lit(sys.argv[1]); t = d["t"] - d["t"][0]; t0, t1, pas = map(float, sys.argv[2:5]); k = sys.argv[5].split(",")
print(av, "%d images, de %.1f a %.1f s" % (len(t), t[0], t[-1])); print("%7s " % "t" + " ".join("%9s" % x[:9] for x in k)); der = -1e9
for j in np.nonzero((t >= t0) & (t <= t1))[0]:
    if t[j] - der < pas: continue
    der = t[j]; print("%7.2f " % t[j] + " ".join("%9.3g" % d[x][j] for x in k))
