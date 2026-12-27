# -*- coding: utf-8 -*-
"""fin de chaque phase d'un essai : temperature de turbine, et est-elle posee ?  python fins_itt.py <csv> ..."""
import csv, sys
for F in sys.argv[1:]:
    L = [l for l in open(F, encoding="utf-8-sig") if not l.startswith("#")]; P = []
    for r in csv.DictReader(L):
        try: v = dict(ph=r["phase"], **{k: float(r[k]) for k in ("t", "itt", "ng", "debit", "couple", "np", "tas", "alt", "temp")})
        except (ValueError, TypeError): continue
        if not P or P[-1][0]["ph"] != v["ph"]: P.append([])
        P[-1].append(v)
    print("== " + F.split("/")[-1])
    for d in P:
        fin = d[-1]; av = [v for v in d if v["t"] <= fin["t"] - 2]
        if len(d) < 30 or not av: continue
        m = [v for v in d if v["t"] >= fin["t"] - 1]; moy = lambda k: sum(v[k] for v in m) / len(m)
        print("  %-30s %5.1f s  itt %6.1f (%+6.2f/s)  ng %5.1f  debit %4.0f  couple %5.1f  np %5.0f  tas %4.0f  alt %6.0f  air %5.1f" % (d[0]["ph"][:30], fin["t"] - d[0]["t"], fin["itt"], (fin["itt"] - av[-1]["itt"]) / (fin["t"] - av[-1]["t"]), moy("ng"), moy("debit"), moy("couple") / 24.42, moy("np"), moy("tas"), moy("alt"), moy("temp")))
