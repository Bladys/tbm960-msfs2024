import json, collections
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/brouillon/"
a = json.load(open(B + "attribution.json", encoding="utf-8"))
print(collections.Counter(x["code"][:3] for x in a["disjoncteurs"]))
for x in a["disjoncteurs"]:
    if x["gravure"] in ("PFD 1", "PFD 2") or x["code"] in ("DIS-010", "EXT-013"): print(x)
print(collections.Counter((x["code"][:3], x["module"]) for x in a["commandes"]))
print([ (x["code"], x["gravure"], x["planche"]) for x in a["commandes"] if "avant" in (x["planche"] or "")])
print(sum(x["nombre"] if isinstance(x["nombre"], int) else 1 for x in a["commandes"]))
