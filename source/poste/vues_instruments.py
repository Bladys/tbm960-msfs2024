# -*- coding: utf-8 -*-
"""Vues d'instruments proposees pour cameras.cfg : place, cap, tangage, zoom, volant masque ; rendu de chacune, sous tension, au champ du jeu.
python vues_instruments.py            rend toutes les vues (images/v1_....jpg)
python vues_instruments.py cfg        ecrit sortie/config/cameras_instruments_extrait.cfg
Champ vertical = arctan(zoom x 3,3125) [D] page cameras.cfg ; verifie sur l'image du jeu p4_cockpit.png : 0.35 donne 49 degres (champ horizontal 80 en 16/9) [M]"""
import sys, uuid
import numpy as np
import vue as V, etats as E, sous_tension as T
OEIL = np.array([12.6, 22.3, -142.5]); CFG = "H:/TBM 980/TBM 960/TBM projet tempo/poste/sortie/config/cameras_instruments_extrait.cfg"
ESPACE = uuid.UUID("5d6f1f0e-7c1b-4a52-9b0a-9c6a2f6b9601")
champ = lambda z: float(np.tan(np.arctan(z * 3.3125) / 2))
G, DR = "TBM960_VOLANT_G_MASQUE", "TBM960_VOLANT_D_MASQUE"
# nom interne, titre affiche, place H (pouces), point vise H, zoom, variables, ce qu'on y fait
VUES = [
    ("INSTRUMENT_ECRAN_PILOTE", "Écran du pilote", (12.8, 14.4, -124.6), (12.8, 13.2, -113.2), .30, G, "Écran de pilotage, en entier : le volant s'efface tant que la vue est choisie"),
    ("INSTRUMENT_ECRAN_CENTRAL", "Écran central", (0., 14.4, -124.6), (0., 13.2, -113.2), .30, None, "Moteur, carburant et listes de contrôle"),
    ("INSTRUMENT_PYLONE", "Pylône : gaz, volets, compensateurs, carburant", (1.6, 15.5, -134.5), (0., 1.0, -119.5), .30, None, "Manette des gaz, levier de volets, molette de profondeur, ailerons, GND FEATHER, sélecteur"),
    ("INSTRUMENT_TRAIN", "Train et frein de parc", (10.9, 10.6, -127.6), (10.9, 6.7, -114.3), .30, G, "Levier et voyants du train, frein de parc : le volant du pilote s'efface tant que la vue est choisie"),
    ("INSTRUMENT_PLAFOND_MOTEUR", "Plafond : électricité et moteur", (-3.2, 23.8, -142.0), (-3.2, 31.5, -132.1), .30, None, "Barre jaune, SOURCE, GENERATOR, IGNITION, ENGINE MODE, AUX BP, FUEL SEL, STARTER, AP/TRIMS"),
    ("INSTRUMENT_PLAFOND_FEUX", "Plafond : éclairage", (6.9, 23.8, -142.0), (6.9, 31.5, -132.1), .30, None, "TEST, phares, navigation, éclats, éclairage intérieur"),
]


def angles(o, v):
    d = np.array(v, float) - np.array(o, float); return np.degrees(np.arctan2(-d[0], d[2])), np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2])))      # cap (droite +), tangage (haut +)


def rendus(noms):
    V.eclaire = T.eclaire; etat = dict(POSTE_SOURCE=50, POSTE_GENERATRICE=50, POSTE_NAV=100, POSTE_ECLATS=100, POSTE_FREIN_PARC=100, POSTE_AUX_BP=100, POSTE_AP_TRIMS=100, POSTE_CAPOT_MOTEUR=100, POSTE_MODE_MOTEUR=100, POSTE_FEUX_EXT=45)
    lu = dict({m: 1.6 for m in E.K.LAMPE}, TBM960_POSTE_LAMPE_ROUGE_CLAIRE=0, TBM960_POSTE_LAMPE_TRAIN=0)
    for i, (n, t, o, v, z, var, d) in enumerate(VUES, 1):
        if noms and str(i) not in noms: continue
        sans = ("POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_MAN", "POSTE_GND_FEATHER_ON") + (("POSTE_COLONNE_VOLANT_G",) if var == G else ()); D = E.poste(sans=sans, **etat); D.lueur.update(lu); f = "v%d_%s.jpg" % (i, n.split("_", 1)[1].lower()); V.rend(D, np.array(o), np.array(v), champ(z), 1280, 720, "vi", fichier=f); c, t_ = angles(o, v); print(f, "cap %.1f tangage %.1f" % (c, t_), flush=True)


def cfg(premier=29):
    L = ["; Vues d'instruments proposees, a ajouter a la fin de common\\config\\cameras.cfg (les numeros se suivent : 0 a 28 sont pris au 24/12/2026)",
         "; Ordre conseille par la page Implementing Cameras [D] : ecrans, pylone, puis le reste ; zoom 0.30 [D]. Dix vues d'instruments au plus ont un raccourci clavier [D]",
         "; VarToggle_EX1 : la variable passe a 1 tant que la vue est choisie et revient a 0 en la quittant [D]. Ici elle masque le volant du pilote (comportement VOLANT_G_VISIBLE du module TBM960_Poste)",
         "; Tangage positif vers le haut, comme dans le reste du fichier",
         "; InitialXyz compte depuis eyepoint = -15.484, -1.050, 1.858 : a refaire si l'oeil change (poste/outils/vues_instruments.py cfg). Cadrages verifies sur le modele 3D, pas dans le jeu [M]", ""]
    for i, (n, t, o, v, z, var, d) in enumerate(VUES):
        o = np.array(o, float); x = (-(o[0] - OEIL[0]), o[1] - OEIL[1], o[2] - OEIL[2]); c, ta = angles(o, v)
        L += ["[CAMERADEFINITION.%d]" % (premier + i), 'Title = "%s"' % n, 'UITitle = "%s"' % t, "GUID = {%s}" % str(uuid.uuid5(ESPACE, n)).upper(), 'Description = "%s"' % d, 'Origin = "Virtual Cockpit"', 'Category = "Cockpit"', 'SubCategory = "Instrument"', 'SubCategoryItem = "None"', "InitialZoom = %.2f" % z,
              "InitialXyz = %.3f, %.3f, %.3f" % tuple(k * .0254 for k in x), "InitialPbh = %.1f, 0.0, %.1f" % (ta, c + 0.)] + (['VarToggle_EX1 = "%s"' % var] if var else []) + [""]
    open(CFG, "w", encoding="utf-8", newline="\n").write("\n".join(L)); print(CFG)


if __name__ == "__main__":
    if "cfg" in sys.argv[1:]: cfg()
    else: rendus([a for a in sys.argv[1:] if a.isdigit()])
