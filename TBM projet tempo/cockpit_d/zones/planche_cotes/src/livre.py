# -*- coding: utf-8 -*-
"""livre.py : fiches qui accompagnent la forme basse : voyants.json (ce qui allume chaque lampe) et noms_kit.json (correspondance avec les noms du kit G3000).
Sources : faits_commandes.md ch. 4 et 8 (manuel officiel) ; faits_avionique.md ch. 3.6. [E] : estime."""
import atelier as A, pieces as P

OFF = "commande sur OFF, reseau de bord alimente"; E = " [E : couleur ou condition non donnee par le manuel]"
ALLUME = {
    "GAU_001": {"ROUGE": "retroeclairage, des que le reseau de bord est alimente ; mode composite quand la commande est pressee"},
    "DRO_004": {"ROUGE": "retroeclairage, des que le reseau de bord est alimente ; mode composite quand la commande est pressee"},
    "GAU_003": {"BLANC": OFF, "VERT": "chauffage des sieges autorise (ON)"}, "GAU_012": {"BLANC": OFF, "VERT": "reglette des disjoncteurs allumee (ON)" + E},
    "GAU_038": {"OFF": "commande ANCILL. sur OFF" + E, "ON": "commande ANCILL. sur ON" + E}, "GAU_016": {"MICRO": "micro du casque choisi", "MASK": "micro du masque choisi" + E},
    "GAU_018": {"BLANC": OFF, "VERT": "phare de givre allume (ON)"}, "GAU_019": {"AUTO": "mode AUTO", "MAN": "mode MAN, ou panne de la carte du panneau"},
    "GAU_020": {"OFF": "separateur inertiel sur OFF", "ON_BLEU": "separateur sur ON en mode AUTO", "ON_VERT": "separateur sur ON en mode MAN"},
    "GAU_021": {"BLANC": OFF, "BLEU": "degivrage voilure en marche, mode AUTO", "VERT": "degivrage voilure en marche, mode MAN", "ROUGE": "panne du degivrage voilure"},
    "GAU_022": {"BLANC": OFF, "BLEU": "degivrage helice en marche, mode AUTO", "VERT": "degivrage helice en marche, mode MAN", "ROUGE": "panne du degivrage helice"},
    "GAU_023": {"BLANC": OFF, "BLEU": "pare-brise chauffant en marche, mode AUTO", "VERT": "pare-brise chauffant en marche, mode MAN"},
    "GAU_024": {"ON": "rechauffage des pitots et de la sonde de decrochage en marche", "OFF": "rechauffage coupe" + E},
    "GAU_025": {"VERT": "train avant verrouille bas ; clignote a 16 Hz (CHECK DOWN), a 1 Hz (LIGHT TEST)"}, "GAU_026": {"VERT": "train gauche verrouille bas ; clignote a 16 Hz (CHECK DOWN), a 1 Hz (LIGHT TEST)"}, "GAU_027": {"VERT": "train droit verrouille bas ; clignote a 16 Hz (CHECK DOWN), a 1 Hz (LIGHT TEST)"},
    "GAU_028": {"ROUGE": "train ni haut ni bas verrouille ; clignote a 1 Hz (LIGHT TEST)"}, "GAU_030": {"AMBRE": "clignote pendant que la pompe hydraulique du train tourne ; clignote a 1 Hz (LIGHT TEST)"},
    "CEN_040": {"NORM": "regulation normale de la cabine", "DUMP": "vidange de la cabine pressee" + E}, "CEN_045": {"BLANC": "la cabine garde ses propres reglages" + E, "VERT": "le poste impose ses reglages a la cabine" + E}, "CEN_046": {"BLANC": "desembuage coupe", "VERT": "desembuage en marche (10 min au plus)" + E}}


def voyants(zone):
    """Une fiche par noeud lumineux. Arrete tout si une lampe n'a pas sa condition."""
    L = []
    for x in P.VOYANTS:
        n = x["noeud"]; code = "GAU_030" if n.startswith("GAU_030") else n.split("_LUM")[0]; c = x["couleur"]; q = ALLUME[code][c]; L.append(dict(noeud=n, code=code, inscription_ou_couleur=c, cellule=x["cellule"], couleur=COULEUR.get(c, COULEUR.get(x["cellule"], c)), ce_qui_l_allume=q))
    assert len({x["noeud"] for x in L}) == len(L), "deux lampes ont le meme nom"; A.ecrit_json(A.dossier(zone, "sortie") + "/voyants.json", L); print(len(L), "voyants decrits"); return L


COULEUR = {"OFF": "BLANC", "ON": "VERT", "AUTO": "BLEU", "MAN": "VERT", "MICRO": "VERT", "MASK": "BLANC", "NORM": "VERT", "DUMP": "AMBRE", "ON_VERT": "VERT", "ON_BLEU": "BLEU", "TRAIN_N": "VERT", "TRAIN_L": "VERT", "TRAIN_R": "VERT", "GEAR_UNSAFE": "ROUGE"}


def noms_kit(zone):
    """Noms attendus par les gabarits du kit G3000 -> nos noeuds."""
    g = {}
    for i, (c, x) in enumerate((("CEN_032", "L"), ("CEN_036", "R")), 1):
        k = int(c[-2:]); n = lambda d: "CEN_%03d" % (k + d)
        g["AS3000_TSC_%d" % i] = c + "_VERRE"; g["AS580_KNOB_01_" + x] = n(1); g["AS580_KNOB_01_SMALL_" + x] = n(1) + "_PETIT"; g["AS580_Push_KNOB_01_SMALL_" + x] = n(1) + "_PETIT"; g["AS580_KNOB_02_" + x] = n(3); g["AS580_Push_KNOB_02_" + x] = n(3)
        for j in (1, 2, 3): g["AS580_Push_0%d_%s" % (j, x)] = n(2) + "_0%d" % j
    g["AUTOPILOT_Knob_Baro_1"] = "GAU_002"; g["AUTOPILOT_Knob_Baro_1_push"] = "GAU_002"; g["AUTOPILOT_Knob_Baro_2"] = "DRO_005"; g["AUTOPILOT_Knob_Baro_2_push"] = "DRO_005"
    d = dict(source="faits_avionique.md ch. 3.6", gabarits=dict(GTC="WT_G3000_GTC_Template, ORIENTATION=Horizontal, DISPLAY_POS=L (gauche) ou R (droite)", BARO="WT_G3000_Knob_Baro_Template, 36 crans par tour"), kit_vers_noeud=g, ecrans={"CEN_032_VERRE": dict(page="WTG3000_GTC.html?Index=1", taille=[1280, 768]), "CEN_036_VERRE": dict(page="WTG3000_GTC.html?Index=2", taille=[1280, 768])}, remarque="Un meme noeud sert a la rotation et a l'appui : ses deux mouvements sont dans mouvements.json.")
    A.ecrit_json(A.dossier(zone, "sortie") + "/noms_kit.json", d); return d
