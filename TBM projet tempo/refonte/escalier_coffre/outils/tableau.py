# -*- coding: utf-8 -*-
"""tableau par piece : python tableau.py apres.json [avant.json] [tri|som|ecart]"""
import json, sys
E = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; d = json.load(open(E + sys.argv[1], encoding="utf-8")); a = json.load(open(E + sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 and sys.argv[2] != "-" else {}; m = sys.argv[3] if len(sys.argv) > 3 else "som"
L = [(n, v, a.get(n)) for n, v in d.items()]; L.sort(key=lambda q: -q[1][m if m in ("tri", "som", "aire") else "som"]); st = ss = 0
for n, v, b in L[:int(sys.argv[4]) if len(sys.argv) > 4 else 99]:
    print("%-34s %s %6d tri %6d som %5.2f  pos %5d  aire %7.1f  dens %4.2f niv %s %s | avant %s" % (n, v["atlas"], v["tri"], v["som"], v["som"] / max(1, v["tri"]), v["pos"], v["aire"], v["dens"], v["niv"], ",".join(v["fin"])[:44], ("%d tri %d som" % (b["tri"], b["som"])) if b else "-"))
print("total", sum(v["tri"] for v in d.values()), sum(v["som"] for v in d.values())); print("disparues", [n for n in a if n not in d and a[n]["module"] in {v["module"] for v in d.values()}])
