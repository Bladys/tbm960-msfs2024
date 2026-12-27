# -*- coding: utf-8 -*-
import json, collections, os
I = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "travail", "inventaire.json"), encoding="utf-8")); P = I["pieces"]
def tab(cle):
    D = collections.defaultdict(lambda: [0] * 7)
    for n, r in P.items():
        k = cle(n, r); d = D[k]; d[0] += 1; d[1] += r["tri"]; d[2] += r["vus"] if r["vus"] is not None else r["tri"]; d[3] += r["som"]; d[4] += r["pos"]; d[5] += r["posn"]; d[6] += r["posu"]
    for k, d in sorted(D.items(), key=lambda e: str(e[0])): print("%-62s %4d pieces %7d tri %7d vus | som %7d pos %7d +norm %7d +uv %7d" % (k, *d))
print("cles des proprietes :", collections.Counter(k for r in P.values() for k in r["props"]))
print("---- module"); tab(lambda n, r: r["props"].get("module"))
print("---- module, noeud"); tab(lambda n, r: (r["props"].get("module"), r["noeud"], "etire" if r["etire"] else ""))
print("---- planche"); tab(lambda n, r: r["props"].get("atlas"))
print("---- module, planche"); tab(lambda n, r: (r["props"].get("module"), r["props"].get("atlas")))
