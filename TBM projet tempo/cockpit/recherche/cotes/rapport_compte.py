# -*- coding: utf-8 -*-
import json
J = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_cotes.json", encoding="utf-8"))
print("sans taille :", [e["nom"][:34] for e in J["elements"] if e["largeur_mm"] is None][:80])
print("choix :", J["choix_par_defaut"][:120]); print("sections :", len(J["volume"]["sections"]), J["volume"]["sections"][0]["a"], J["volume"]["sections"][-1]["a"])
t = open("rapport_final.txt", encoding="utf-8").read().strip(); print("RAPPORT", len(t), "caracteres")
