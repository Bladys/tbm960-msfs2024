# Liste les éléments de l'inventaire absents de l'attribution, et quelques fiches utiles à la relecture.
import json, sys
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
inv = json.load(open(F + "faits_commandes.json", encoding="utf-8"))["elements"]
j = json.load(open(F + "faits_msfs_technique.json", encoding="utf-8"))
vus = {x["code"] for k in ("commandes", "disjoncteurs", "disjoncteurs_en_option") for x in j[k]}
c = lambda s, n: str(s or "").replace("\n", " ")[:n]
reste = [e for e in inv if e["code"] not in vus]
print(len(inv), len(vus), len(reste))
for e in reste: print(e["code"], "|", c(e.get("gravure"), 46), "|", c(e.get("genre"), 40), "|", c(e.get("fonction"), 90))
print("----")
for e in inv:
    if e["code"] in sys.argv[1:]: print(e["code"], "|", c(e.get("gravure"), 40), "|", e.get("genre"), "|", e.get("positions"), "| repos", e.get("repos"), "|", c(e.get("mouvement"), 130))
