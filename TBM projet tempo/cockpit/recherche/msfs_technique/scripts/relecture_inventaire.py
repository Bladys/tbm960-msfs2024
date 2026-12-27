# -*- coding: utf-8 -*-
"""Croise l'inventaire (354 elements) et l'attribution : elements sans gabarit, genre de commande contre genre de gabarit."""
import json, collections
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
inv = json.load(open(B + "faits_commandes.json", encoding="utf-8"))
d = json.load(open(B + "faits_msfs_technique.json", encoding="utf-8"))
E = inv["elements"]
print("cles d'un element :", list(E[0].keys()))
att = {c["code"]: c for c in d["commandes"]}
dj = {}
for k in ("disjoncteurs", "disjoncteurs_en_option"):
    for c in d[k]:
        for cc in (c.get("codes") or [c.get("code")]): dj[cc] = c
print("attribues :", len(att), "disjoncteurs :", len(dj))
genres = collections.Counter(e.get("genre") or e.get("type") for e in E)
print("genres :", dict(genres))
reste = [e for e in E if e["code"] not in att and e["code"] not in dj]
print("\nELEMENTS SANS GABARIT :", len(reste))
for e in reste:
    print("  ", e["code"], "|", (e.get("gravure") or "")[:40], "|", e.get("genre") or e.get("type"), "|", str(e.get("positions"))[:60], "|", str(e.get("fonction") or e.get("effet") or "")[:80])
fant = [c for c in list(att) + list(dj) if c not in {e["code"] for e in E}]
print("\ncodes attribues absents de l'inventaire :", fant[:20], len(fant))
