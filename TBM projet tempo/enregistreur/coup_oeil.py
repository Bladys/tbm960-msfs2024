# -*- coding: utf-8 -*-
"""apercu d'un fichier d'essais : quelques colonnes, une ligne par demi-seconde ; python coup_oeil.py <csv> <colonnes,...> [phase]"""
import sys
sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0]); import analyse_sol as a
av, d = a.lit(sys.argv[1]); K = sys.argv[2].split(","); ph = sys.argv[3] if len(sys.argv) > 3 else None; pas = float(sys.argv[4]) if len(sys.argv) > 4 else .5; t = d["t"] - d["t"][0]; der = -9; pr = None
print(av, len(t), "images, %.1f par seconde" % (len(t) / t[-1])); print("%7s %-24s" % ("t", "phase") + "".join("%10s" % k for k in K))
for i in range(len(t)):
    if ph and ph not in d["phase"][i]: continue
    if t[i] - der >= pas or d["phase"][i] != pr: der = t[i]; pr = d["phase"][i]; print("%7.1f %-24s" % (t[i], pr[:24]) + "".join("%10.4g" % d[k][i] for k in K))
