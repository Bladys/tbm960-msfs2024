import json
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/brouillon/"
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
a = json.load(open(B + "attribution.json", encoding="utf-8"))
c = {e["code"]: e for e in json.load(open(F + "faits_commandes.json", encoding="utf-8"))["elements"]}
for x in a["commandes"]:
    if x["origine"] == "genre":
        e = c[x["code"]]
        print(x["code"], "|", x["gravure"], "|", x["genre"], "|", x["gabarit"].replace("ASOBO_CT_", "").replace("_Template", ""), "|", (e.get("fonction") or "")[:110], "|", (e.get("mouvement") or "")[:50], "|", x["nombre"])
