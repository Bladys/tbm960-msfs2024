"""petites.py : dans chaque matiere, triangles des petites pieces (< 3 cm) repetees, par famille de forme"""
import pickle, sys, numpy as np
W = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/exterieur/travail/"
for mod in ("FUSELAGE", "CAPOT", "AILE_GAUCHE"):
    R = pickle.load(open(W + "compo_%s.pkl" % mod, "rb")); T = {}
    for no, ma, g, inv, nt, ar, lo, hi in R:
        t = (hi - lo).max(1); p = t < .03; k = ma.replace("TBM960_", "")
        d = T.setdefault(k, dict(n=0, tri=0, fam={})); d["n"] += int(p.sum()); d["tri"] += int(nt[p].sum())
        for a, b in zip(nt[p], np.round(t[p] * 1000)): d["fam"][(int(a), int(b))] = d["fam"].get((int(a), int(b)), 0) + 1
    print("==", mod)
    for k, d in sorted(T.items(), key=lambda e: -e[1]["tri"])[:7]:
        if d["tri"] > 300: print("  %-18s %5d petites pieces, %6d triangles ; familles (triangles, mm) x nombre : %s" % (k, d["n"], d["tri"], ", ".join("(%d t, %d mm) x %d" % (a + (n,)) for a, n in sorted(d["fam"].items(), key=lambda e: -e[0][0] * e[1])[:7])))
