# -*- coding: utf-8 -*-
"""Memoire du poste (demande du 28/12/2026) : au premier depart a froid la barre de coupure est baissee ; ensuite le poste revient comme il a ete laisse.
Les positions sont tassees dans des variables MEM_* gardees d'un vol a l'autre par le jeu ([LocalVars_EX1] de systems.cfg, liste GARDEES ci-dessous, lue par integre.py).
MEM_N = numero du vol, garde aussi ; MEM_NV = sa copie non gardee : si les deux different, c'est que le jeu (ou le secours des ecrans, 57_memoire.js) vient de poser la sauvegarde en retard, on la reprend alors.
Depart moteur en marche ou en vol : rien n'est repris, la barre est levee. Ne sont pas gardes : STARTER, ELT, frein de parc, volets, trims, reglages de l'avionique.
Changer l'ordre ou le contenu de ENUMS, SUITES ou de la liste des disjoncteurs : augmenter VERSION, sinon une vieille memoire serait mal relue."""
import json
VERSION = 1
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements/"
ENUMS = ("BARRE SOURCE GENERATRICE ENGINE_MODE CAPOT_MOTEUR AUX_BP AP_TRIMS PHARES PULSE NAV ECLATS LUM_CABINE LUM_ACCES PROJECTEUR_G PROJECTEUR_D PLAF_G PLAF_D BOUCHE_PLAFOND_1 BOUCHE_PLAFOND_2 PARE_SOLEIL_G PARE_SOLEIL_D "
         "OXY_PASSAGERS_POS OXY_CACHE OXYGENE_POS BACKUP_1_POS BACKUP_2_POS MICRO_CACHE MICRO_MASQUE BOUCHE_PILOTE BOUCHE_DROITE DUMP DUMP_CACHE BLEED FAN CABINE_CTRL DESEMBUAGE STATIQUE_POS RAM_AIR GND_FEATHER_GARDE SELECTEUR FUEL_MAN ESS_TIE TIE_CACHE "
         "PINCE_G PINCE_D SIEGES SIEGE_01_POS SIEGE_02_POS ACCOUDOIR_01 ACCOUDOIR_02 BOUCLE_01 BOUCLE_02 TRAPPE_POMPE BYPASS ANCILL_CACHE LUM_DISJ LUM_GIVRE DEGIV_MAN SEPARATEUR BOUDINS HELICE_DEGIV PAREBRISE PITOT VOLANT_G_MASQUE VOLANT_D_MASQUE "
         + " ".join("MASQUE_0%d_%s" % (k, x) for k in (1, 2) for x in ("PUR", "URG", "LUNETTES", "BRUIT"))).split()          # entiers de 0 a 7, cinq par variable
SUITES = ["LUM_SECOURS", "LUM_PANNEAU", "TEMP"] + ["SIEGE_0%d_%s" % (k, x) for k in (1, 2) for x in ("AVANCE", "HAUTEUR", "DOSSIER")]          # reglages continus, une variable chacun
LIGNES = sorted({d["ligne"] for d in json.load(open(D + "electricite.json", encoding="utf-8"))["disjoncteurs"].values()})          # quinze par variable
PAR_E, PAR_D = 5, 15
_paq = lambda L, n: [L[i:i + n] for i in range(0, len(L), n)]
PE, PD = _paq(ENUMS, PAR_E), _paq(LIGNES, PAR_D)
GARDEES = [("MEM_OK", 0), ("MEM_N", 0)] + [("MEM_E%d" % (i + 1), 0) for i in range(len(PE))] + [("MEM_S%d" % (i + 1), 0) for i in range(len(SUITES))] + [("MEM_D%d" % (i + 1), 0) for i in range(len(PD))]

DEPART = """L_MEM_T = min(L_MEM_T + 1, 1000)
bon = L_MEM_OK == VV or L_MEM_OK == WW
if L_MEM_T <= 8 and (not A_SOL or A_COMB or A_VANNE or A_NG > 5): L_MEM_CHAUD = 1
if L_MEM_T == 8 and L_MEM_CHAUD == 0 and not bon:
    L_BARRE = 0
    L_SOURCE = 0
    L_GENERATRICE = 0
    L_ELEC_CMD = 10
if L_MEM_T >= 8 and L_MEM_T <= 40 and L_MEM_CHAUD == 0 and L_MEM_REPRISE == 0 and bon: L_MEM_REPRISE = 1
if L_MEM_T > 8 and L_MEM_T < 60 and L_MEM_CHAUD == 0 and L_STARTER == 0 and L_DEPART_AUTO and A_COMB and A_NG > 50:
    L_MEM_CHAUD = 1
    L_BARRE = 1
    L_SOURCE = 1
    L_GENERATRICE = 1
    L_ELEC_CMD = 10
tard = L_MEM_T > 40 and (L_MEM_N != L_MEM_NV or (L_MEM_T < 300 and L_MEM_OK == VV))
if tard and L_MEM_T < 300 and L_MEM_CHAUD == 0 and bon and not A_COMB and not A_DEMAR: L_MEM_REPRISE = 1
if L_MEM_T == 40 or tard:
    L_MEM_OK = WW if L_MEM_T < 300 else VV
    L_MEM_N0 = L_MEM_N
    L_MEM_N = (L_MEM_N + 1) % 1000000
    L_MEM_NV = L_MEM_N
    L_MEM_PAUSE = 0
if L_MEM_T == 300:
    L_MEM_OK = VV
    L_MEM_PAUSE = 0
""".replace("VV", str(VERSION)).replace("WW", str(VERSION + 10))          # VERSION + 10 : premiere minute du vol, pour reconnaitre une sauvegarde posee en retard par le jeu


def reprise():
    s = "if L_MEM_REPRISE == 1:\n"
    for i, p in enumerate(PE):
        for j, v in enumerate(p): s += "    L_%s = %s\n" % (v, "L_MEM_E%d %% 8" % (i + 1) if j == 0 else "floor(L_MEM_E%d / %d) %% 8" % (i + 1, 8 ** j))
    for i, v in enumerate(SUITES): s += "    L_%s = L_MEM_S%d\n" % (v, i + 1)
    return s + "    L_ELEC_CMD = 10\n    L_FEUX_CMD = 10\n    L_SELECTEUR_CMD = 5\n    L_MEM_REPRISE = 2\n"


def garde():
    s = "if L_MEM_T > 40 and L_MEM_N == L_MEM_NV and (L_MEM_T >= 300 or L_MEM_OK == %d) and L_MEM_PAUSE == 0 and (L_MEM_REPRISE == 0 or L_MEM_REPRISE == 3):\n" % (VERSION + 10)
    for i, p in enumerate(PE): s += "    L_MEM_E%d = %s\n" % (i + 1, " + ".join("L_%s" % v if j == 0 else "L_%s * %d" % (v, 8 ** j) for j, v in enumerate(p)))
    for i, v in enumerate(SUITES): s += "    L_MEM_S%d = L_%s\n" % (i + 1, v)
    return s


def disjoncteurs():
    s = "if L_MEM_REPRISE == 2:\n"
    for i, p in enumerate(PD):
        for j, v in enumerate(p): s += "    if %s > 0 and not TIRE(\"%s\"): K(\"ELECTRICAL_LINE_BREAKER_TOGGLE\", N(\"%s\"))\n" % ("L_MEM_D%d %% 2" % (i + 1) if j == 0 else "floor(L_MEM_D%d / %d) %% 2" % (i + 1, 2 ** j), v, v)
    s += "    L_MEM_REPRISE = 3\nelif L_MEM_T > 40 and L_MEM_N == L_MEM_NV and (L_MEM_T >= 300 or L_MEM_OK == %d) and L_MEM_PAUSE == 0 and L_MEM_REPRISE != 1:\n" % (VERSION + 10)
    for i, p in enumerate(PD): s += "    L_MEM_D%d = %s\n" % (i + 1, " + ".join("TIRE(\"%s\")" % v if j == 0 else "TIRE(\"%s\") * %d" % (v, 2 ** j) for j, v in enumerate(p)))
    return s


AUTOS_MEMOIRE = [("AUTO_MEMOIRE", 5, "Mémoire du poste : premier départ à froid barre de coupure baissée, puis le poste revient comme il a été laissé ; moteur en marche, rien n’est repris", DEPART + reprise()),
                 ("AUTO_MEMOIRE_GARDE", 2, "Range deux fois par seconde les positions du poste dans les variables gardées d’un vol à l’autre", garde()),
                 ("AUTO_MEMOIRE_DISJ", 2, "Même mémoire pour les 78 disjoncteurs", disjoncteurs())]
if __name__ == "__main__": print(len(ENUMS), "positions,", len(SUITES), "reglages,", len(LIGNES), "disjoncteurs dans", len(GARDEES), "variables gardees")
