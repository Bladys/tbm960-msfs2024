# -*- coding: utf-8 -*-
"""Écrit LISEZMOI.md : le texte vient de lisezmoi_modele.md, les chiffres de commandes.json, rapport.json et essai/resultats.txt.

    python outils/ecrit_lisezmoi.py"""
import json, os, re, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"; lit = lambda f: json.load(open(ICI + f, encoding="utf-8"))
QUOI = {"caches": "cache baissé : souris refusée, événements acceptés ; trappe de la pompe dans l'ordre", "noms": "nœuds, animations, circuits, ordres et variables existent", "positions": "chaque position atteinte au clic, à la roulette et en glissant", "molettes": "molettes sans fin : un ordre par cran", "rheostats": "rhéostats : toute la course, sans dépasser", "poussoirs": "un appui = une action ; appuis longs ; retour", "disjoncteurs": "chaque disjoncteur coupe ses circuits, et eux seuls", "reseau": "batterie, génératrices, groupe de parc, barre de coupure", "demarrage": "listes du manuel, du poste froid au ralenti, puis arrêt",
        "moteur": "abandon, ventilation, départ automatique, rallumage en vol", "monde": "mêmes gestes que l'ancien poste, moteur détaillé", "carburant": "sélecteur, changement automatique, réservoir vide", "givre": "détection, modes AUTO et MAN, pannes", "pression": "altitude de cabine du manuel, DUMP, air de secours, pannes", "oxygene": "masques, débit, bouteille vide ou fermée", "eclairage": "rhéostats, plafonniers, écrans, phares, lampes", "alarmes": "chaque alarme, acquit, essais de voyants", "train": "train, voyants, pompe à main",
        "gouvernes": "trims, volants, pédales, freins", "manette": "cran au ralenti, inversion, gâchette", "pilote": "touches et molettes du pilote automatique", "portes": "porte du pilote et ses repères", "sieges": "sièges, masques, ceintures", "divers": "chronomètre, compteur d'heures, balise, instrument de secours", "variables": "chaque variable a un seul auteur", "repos": "dix minutes sans toucher : aucun ordre envoyé en boucle", "repos_disjoncteurs": "la même chose, chaque disjoncteur tiré"}


GROUPES = [("sept caches rabattables", "SUP_015 SUP_034 GAU_017 GAU_039 CEN_041 CON_009 DIS_002"), ("bouches d'air", "SUP_030 GAU_034 DRO_011"), ("pare-soleil", "SUP_032"), ("sièges, accoudoirs et boucles de ceinture", "SIE_002 SIE_003 SIE_004 SIE_005 SIE_006 SIE_012"), ("deux curseurs des masques (lunettes, NOISE REDUCTION)", "SIE_020 SIE_022"), ("MICRO/MASK", "GAU_016"), ("ANCILL.", "GAU_038"), ("XFR", "CEN_020"), ("DEFOG", "CEN_046"), ("alternats radio des volants", "VOL_005 VOL_016"), ("pinces à papier", "VOL_011 VOL_022"), ("réglage des pédales", "PAL_005 PAL_010"), ("trappe de la pompe et son verrou", "SOL_001 SOL_002")]


def principal():
    J, R = lit("commandes.json"), lit("rapport.json"); C = J["commandes"]; ordre = ["agit sur l'avion", "bouge et garde sa position, sans effet simulé", "décor"]; P = {}
    for x in C: P[x["code"]] = min(P.get(x["code"], 9), ordre.index(x["mention"]))
    n = [sum(v == k for v in P.values()) for k in range(3)]; allume = {re.match(r"[A-Z]{3}_\d{3}", v["noeud"]).group(0) for v in J["voyants"] if re.match(r"[A-Z]{3}_\d{3}", v["noeud"])}; ecrans = {"GAU_007", "GAU_009", "GAU_015", "CEN_029", "DRO_001", "SUP_031"}; vivants = sorted(c for c, v in P.items() if v == 2 and (c in allume or c in ecrans))
    noms = []; reste = {c for c, v in P.items() if v == 1}
    for texte, codes in GROUPES:
        ici = [c for c in codes.split() if c in reste]; reste -= set(ici)
        if ici: noms.append(texte)
    noms += ["%s (`%s`)" % (next(x["nom"] for x in C if x["code"] == c), c) for c in sorted(reste)]
    import essais_vus; B, vieux = essais_vus.bancs(ICI, list(QUOI)); L = ["| Banc | Contrôles | Fautes | Ce qu'il vérifie |", "|---|---|---|---|"] + ["| `%s` | %s | %s | %s |" % (b, "{:,}".format(int(k)).replace(",", " "), m, QUOI.get(b, "")) for b, k, m in B]; L.append("| **Total** | **%s** | **%d** | |" % ("{:,}".format(sum(int(k) for _, k, _ in B)).replace(",", " "), sum(int(m) for *_, m in B)))
    manque = sorted({a[1] for a in R["laisses_de_cote"]}); Q = lit("prises.json")["prises"]; D = {x["code"] for x in C if x["code"].startswith("DIS_") and "LIAISON" not in (x.get("composant") or "") and x["mention"] == ordre[0]}
    mal = sum(int(m) for *_, m in B); absents = [b for b in QUOI if b not in {x[0] for x in B}] + vieux
    S = dict(PRISES=len(Q), LISTE_PRISES="\n".join("| `%s` | `%s` | %s |" % (q["nom"], q["parent"], q["prend"]) for q in Q), ETAT=("sans faute aux %d bancs" % len(B)) if B and not mal and not absents else "avec %d faute(s) aux %d bancs ; à refaire sur la dernière version : %s" % (mal, len(B), ", ".join(absents) or "aucun"), PIECES=len(P), AGIT=n[0], BOUGE=n[1], DECOR=n[2], VIVANTS=len(vivants), VOYANTS=len(J["voyants"]), DISJ=len(D), LIES=len(J["animations"]), HORS=len(J["hors_poste"]), COMPOSANTS=R["composants"], ATTENTE="Aucun n'attend sa pièce." if not manque else "%d autres attendent leur pièce ou leur mouvement : %s." % (len(R["laisses_de_cote"]), ", ".join("`%s`" % x for x in manque)), LISTE_BOUGE=" ; ".join(dict.fromkeys(noms)), BANCS="\n".join(L))
    x = open(ICI + "outils/lisezmoi_modele.md", encoding="utf-8").read()
    for k, v in S.items(): x = x.replace("{%s}" % k, str(v))
    assert not re.search(r"\{[A-Z_]+\}", x), re.findall(r"\{[A-Z_]+\}", x); open(ICI + "LISEZMOI.md.neuf", "w", encoding="utf-8", newline="\n").write(x); os.replace(ICI + "LISEZMOI.md.neuf", ICI + "LISEZMOI.md"); print({k: v for k, v in S.items() if k not in ("BANCS",)}); print("\n".join(L)); print("vivants", vivants)


if __name__ == "__main__": principal()
