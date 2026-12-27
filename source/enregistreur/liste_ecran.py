# -*- coding: utf-8 -*-
"""Toutes les variables lues par les ecrans et par le poste, a relire dans le jeu avec Ordres.exe (aucune commande, sauf la generatrice)."""
import os, re
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(ICI, "..")
js = open(os.path.join(R, "avion/projet/paquet/PackageSources/Copys/rays-aircraft-tbm960-nez/Ecran/TBM960_Ecran.js"), encoding="utf-8").read(); vu, L = set(), []
for n, v, u in re.findall(r'l\.ajouter\("(\w+)", "([^"]+)", "([^"]+)"', js):
    if v in vu: continue
    vu.add(v); L.append("%s | - | 0 | 0 | %s;%s | -99999 | .1 | .1" % (n, v, u))
xml = open(os.path.join(R, "poste/sortie/model/TBM960_POSTE.xml"), encoding="utf-8").read(); U = {"bool": "Bool", "number": "number", "percent": "percent"}
for v, u in re.findall(r"\(A:([A-Z0-9 ]+(?::\d+)?), *([A-Za-z ]+)\)", xml):
    if v in vu: continue
    vu.add(v); L.append("poste | - | 0 | 0 | %s;%s | -99999 | .1 | .1" % (v, u))
G = ["GENERATOR ACTIVE:1;Bool", "GENERATOR VOLTAGE:1;volts", "GENERATOR AMPS:1;amperes", "BUS VOLTAGE:1;volts", "BUS AMPS:1;amperes", "BATTERY LOAD:1;amperes", "BATTERY VOLTAGE:1;volts"]
for e, s in (("ALTERNATOR_OFF", 0), ("ALTERNATOR_ON", 1)):
    L.append("generatrice %d | %s | 1 | 0 | ELECTRICAL GENERATOR SWITCH:1;Bool | %d | .1 | 2" % (s, e, s)); L.append("attente | - | 0 | 0 | ELECTRICAL GENERATOR SWITCH:1;Bool | -1 | .1 | 2"); L += ["generatrice a %d | - | 0 | 0 | ELECTRICAL %s | -99999 | .1 | .1" % (s, g) for g in G]
open(os.path.join(ICI, "ordres_ecran.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print(len(L), "lignes")
