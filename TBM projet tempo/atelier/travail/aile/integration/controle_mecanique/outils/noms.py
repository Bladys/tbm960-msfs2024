import sys; sys.path.insert(0, sys.path[0]); import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]
P = lit(A[0], "g", True); Q = lit(A[0], "d", True)
vus = set()
for p in P + [q for q in Q if q["cote"] == "d"]:
    n, a = normales(p["c0"], p["tri"]); lo, hi = p["c0"].min(0), p["c0"].max(0); k = len(set(coques(p["tri"], len(p["c0"]))))
    print("%-14s %-32s %-20s %s ouv=%d creux=%d %5d tri %3d coques aire %8.2f  boite %s .. %s  %s" % (p["mod"], p["nom"], p["os"], p["cote"] or "-", p["ouvert"], p["creux"], len(p["tri"]), k, a.sum(), lo.round(2).tolist(), hi.round(2).tolist(), ",".join(p["fin"])))
