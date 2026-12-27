# -*- coding: utf-8 -*-
import json
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
inv = {e["code"]: e for e in json.load(open(B + "faits_commandes.json", encoding="utf-8"))["elements"]}
d = json.load(open(B + "faits_msfs_technique.json", encoding="utf-8"))
jeu = {}
for j in d["jeux_de_positions"]:
    for c in j["commandes"]: jeu.setdefault(c, []).append(j["nom"].replace("TBM_", "").replace("_Settings", ""))
print("cles commande :", list(d["commandes"][0].keys()))
for c in d["commandes"]:
    e = inv[c["code"]]
    print(c["code"], "|", (e.get("gravure") or "")[:26], "|", e.get("genre"), "|", "/".join(map(str, e.get("positions") or []))[:70], "| repos", str(e.get("repos"))[:18], "|", (e.get("mouvement") or "")[:46], "||", (c.get("gabarit") or "").replace("ASOBO_", "").replace("_Template", ""), "|", (c.get("reglage_du_kit") or "-").replace("ASOBO_", "").replace("_Settings_Config", ""), "|", ",".join(jeu.get(c["code"], ["-"])), "|", c.get("niveau"))
