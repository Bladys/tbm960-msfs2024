# Ecrit faits_commandes.json depuis les deux tables, ajoute code, page du manuel, classe ; controle les pages. Appel : ecrire_json.py TEXTE_DU_PIM SORTIE_JSON
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vocabulaire as V
import table_cabine  # remplit la table (charge aussi table_poste)
from table_poste import T

texte, sortie = sys.argv[1:3]
brut = open(texte, encoding="utf-8", errors="replace").read()
morceaux = re.split(r"===== pdf page (\d+) =====", brut)
PAGES = {int(morceaux[i]): morceaux[i + 1] for i in range(1, len(morceaux), 2)}


def page_manuel(p):
    m = re.findall(r"Page\s+(\d+A?\.\d+\.\d+)", PAGES.get(p, ""))
    return m[-1] if m else None


# Cadre de chaque panneau sur sa figure, en points PDF (largeur, hauteur) : sert à relire position_relative et taille
CADRES = [
    {"panneau": "EXT LIGHTS", "figure": "7.9.7", "page": 812, "cadre_pt": [192.7, 112.0]},
    {"panneau": "INT LIGHTS", "figure": "7.9.9", "page": 820, "cadre_pt": [153.4, 106.0]},
    {"panneau": "ELECTRIC POWER", "figure": "7.9.2", "page": 796, "cadre_pt": [232.9, 100.8]},
    {"panneau": "ENGINE / FUEL", "figure": "7.6.8 et 7.8.2", "page": 759, "cadre_pt": [279.9, 118.2]},
    {"panneau": "DE ICE SYSTEM", "figure": "7.14.1", "page": 862, "cadre_pt": [233.4, 107.5]},
    {"panneau": "LANDING GEAR", "figure": "7.5.1", "page": 726, "cadre_pt": [141.3, 183.9]},
    {"panneau": "PRESSURIZATION et ECS (un seul cadre pour les deux)", "figure": "7.10.4", "page": 838, "cadre_pt": [121.7, 201.9]},
    {"panneau": "Panneau latéral gauche (trapèze)", "figure": "7.3.18", "page": 672, "cadre_pt": [76.9, 220.1]},
    {"panneau": "PARK BRAKE", "figure": "7.5.6", "page": 737, "cadre_pt": [163.0, 218.6]},
    {"panneau": "Plaque de la console", "figure": "2.9 n° 6", "page": 83, "cadre_pt": [145.5, 149.4]},
    {"panneau": "Panneau de disjoncteurs (cadre sous le bandeau)", "figure": "7.9.3", "page": 803, "cadre_pt": [282.7, 339.0]},
    {"panneau": "AFCS (image matricielle, en pixels et non en points)", "figure": "7.3.7", "page": 644, "cadre_px": [688, 110]}]

ABREV = {"1": "SUP", "2": "GAU", "3": "CEN", "4": "DRO", "5": "CON", "6": "DIS", "7": "VOL", "8": "PAL", "9": "SIE", "10": "VIT", "11": "POR", "12": "SOL", "13": "DIV", "14": "CAB", "15": "EXT"}
rang = Counter()
sorties, sans_page = [], set()
for l in T.lignes:
    z = l["zone"].split(".")[0]
    rang[z] += 1
    l["code"] = f"{ABREV[z]}-{rang[z]:03d}"
    pm = []
    for p in l["page"]:
        x = page_manuel(p)
        if x is None:
            sans_page.add(p)
        pm.append(x)
    l["page_manuel"] = pm
    l["classe"] = "commande" if l["genre"] in V.COMMANDES else "témoin" if l["genre"] in V.TEMOINS else "autre"
    l["a_animer"] = bool(l["mouvement"] not in (V.FIX, V.TOU))
    s = l["source"]
    l["marques"] = [m for m in ("D", "M", "E") if re.search(rf"\b{m}\b", s)] or ["D"]
    ordre = ["code", "zone", "panneau", "repere", "figure", "gravure", "genre", "classe", "nombre", "planche", "option", "positions", "repos", "mouvement", "a_animer", "sens", "fonction",
             "lumiere", "bouge_seul", "position_relative", "taille", "page", "page_manuel", "source", "marques", "note"]
    assert set(ordre) == set(l), set(ordre) ^ set(l)
    sorties.append({k: l[k] for k in ordre})

entete = {
    "titre": "Inventaire des commandes et des témoins du poste du TBM 960",
    "document": "Pilot's Information Manual TBM 960, P/N DMMPIPYEE0EN, Édition 0, Révision 04",
    "regles": {
        "page": "numéros des pages du fichier PDF ; page_manuel donne le numéro imprimé",
        "gravure": "entre parenthèses : élément sans gravure, nommé par nous",
        "nombre": "nombre de pièces identiques",
        "planche": "« les deux », « après MOD70-0800-00 » (960 de série récent, à construire) ou « avant MOD70-0800-00 » (à ne pas construire)",
        "position_relative": "en % de la largeur et de la hauteur du cadre du panneau sur la figure, depuis le coin haut gauche",
        "marques": "D = document officiel, M = mesuré sur une figure, E = estimé"},
    "cadres_mesures": CADRES,
    "elements": sorties}
with open(sortie, "w", encoding="utf-8", newline="\n") as f:
    json.dump(entete, f, ensure_ascii=False, indent=1)
print(len(sorties), "lignes ;", sum(l["nombre"] for l in sorties), "pièces")
print("pages sans numéro imprimé :", sorted(sans_page))
