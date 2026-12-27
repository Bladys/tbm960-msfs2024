"""bilan.py : ou sont les triangles, categories qui ne se recouvrent pas"""
import pickle, numpy as np
from fuite3 import *
res = {}
for mod in ("FUSELAGE", "CAPOT", "AILE_GAUCHE"):
    R = {(no, ma): (inv, (hi - lo).max(1), nt) for no, ma, g, inv, nt, ar, lo, hi in pickle.load(open("compo_%s.pkl" % mod, "rb"))}; T = {}
    for i, (m, no, ma) in enumerate(pc):
        if m != mod: continue
        g = np.flatnonzero(M == i); c = cl[g]; k = ma.replace("TBM960_", ""); r = R.get((no, ma)); t = r[1][r[0]] if r is not None and len(r[0]) == len(g) else np.full(len(g), .1); s = np.where(t < .03, 0, np.where(t < .3, 1, 2)); d = T.setdefault(k, np.zeros(8, int)); d[0] += (c == 3).sum(); d[1] += (c == 1).sum(); d[2] += (c == 2).sum()
        for a in range(3): d[3 + a] += ((c == 0) & (s == a)).sum()
        d[6] += (s == 0).sum(); d[7] += len(g)
    tot = sum(T.values()); print("== %s : jamais vus | seulement ouvert | seulement dedans | dehors < 3 cm | dehors 3-30 cm | dehors > 30 cm || toutes petites pieces | total" % mod)
    for k, d in sorted(T.items(), key=lambda e: -e[1][7]): print("  %-22s %7d %7d %6d %7d %7d %7d || %7d %7d" % ((k,) + tuple(d)))
    print("  %-22s %7d %7d %6d %7d %7d %7d || %7d %7d" % (("TOTAL",) + tuple(tot))); print("  %-22s %6.0f%% %6.0f%% %5.0f%% %6.0f%% %6.0f%% %6.0f%%" % (("",) + tuple(tot[:6] / tot[7] * 100)))
