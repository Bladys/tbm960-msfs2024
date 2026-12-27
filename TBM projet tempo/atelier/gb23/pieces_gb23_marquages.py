# -*- coding: utf-8 -*-
"""Marquages du groupe de parc Guinault GB2/3 : tailles des dessins et pose sur les pièces des autres modules. Aucune géométrie propre : pieces() rend [].

TAILLES : image -> (largeur, hauteur en mm, points par pouce) ; dessins_gb23_marquages.py dessine exactement à ces tailles, la pose les reprend : une seule table pour les deux. 127 points par pouce = 5 pixels par millimètre.
Cotes en millimètres du repère chariot (x vers la gauche, h au-dessus du sol, a vers l'avant), conversion en pouces dans _pose.
[F] place et motif du modèle de la personne ; [P] lu sur la photo ; [R] valeurs de la fiche technique du constructeur (refs/fiche_p1.png, fiche_p2.png) ; [E] place ou texte estimé."""
import numpy as np
import cotes_gb23 as G

IN = 25.4
LOGO_CADRE = (1116.0, 181.0, 1956.0, 816.0)                                       # cadre du logo sur la planche GB23_ALBD.png, pixels ; le dessin occupe x 1122 à 1950, y 187 à 810
LOGO_MM = 187.0 / 828.0                                                           # mm par pixel : le logo fait 187 mm de large

# ================================================================== tailles des dessins
TAILLES = {"gb23_mar_logo": ((LOGO_CADRE[2] - LOGO_CADRE[0]) * LOGO_MM, (LOGO_CADRE[3] - LOGO_CADRE[1]) * LOGO_MM, 127), "gb23_mar_blanche": (100.0, 50.0, 190), "gb23_mar_noire": (76.0, 38.0, 200), "gb23_mar_warning": (144.0, 72.0, 160),
           "gb23_mar_28v": (117.0, 29.25, 160), "gb23_mar_115v": (125.0, 29.25, 160), "gb23_mar_batterie": (124.0, 62.0, 140), "gb23_mar_acide": (58.0, 26.5, 254),
           "gb23_mar_reservoir": (150.0, 42.0, 160), "gb23_mar_moteur": (34.0, 40.0, 254), "gb23_mar_gazole": (56.0, 20.0, 254), "gb23_mar_chaud": (26.0, 52.0, 254), "gb23_mar_lanceur": (44.0, 15.0, 220),
           "gb23_mar_alternateur": (62.0, 34.0, 300), "gb23_mar_masse": (16.0, 16.0, 254), "gb23_mar_levage": (62.0, 14.0, 200), "gb23_mar_constructeur": (100.0, 60.0, 254)}

# ================================================================== pose
DECORS = []
FLANC = {1: ((1, 0, 0), (0, 0, -1)), -1: ((-1, 0, 0), (0, 0, 1))}                  # normale et sens de lecture
ARRIERE, AVANT = ((0, 0, -1), (-1, 0, 0)), ((0, 0, 1), (1, 0, 0))
DESSUS_D = (0, 1, 0), (0, 0, 1)                                                   # à plat sur le dessus, lu depuis le côté droit du chariot, celui du pupitre
NEZ = (0, .4611, 1.0), (1, 0, 0)                                                  # tôle inclinée du nez du capot, mesurée sur CAR_CAPOT : a = 402 à h 558, 0,4611 mm vers l'avant par mm descendu
nez = lambda h: (0.0, h, 402.0 + (558.0 - h) * .4611)


def _pose(nom, sur, o, nx, libelle, ref="", image=None, k=1.0, **q):
    """nom : étiquette, sans son préfixe ; image : dessin, sans son préfixe (le nom par défaut) ; o : centre, mm (x, h, a) ; nx : normale et sens de lecture ; k : agrandissement"""
    l, h, _ = TAILLES["gb23_mar_" + (image or nom)]; n = np.asarray(nx[0], float); n = n / np.linalg.norm(n); x = np.asarray(nx[1], float); x = x - n * float(x @ n); x = x / np.linalg.norm(x); f = lambda v: tuple(float(w) for w in v)
    DECORS.append(dict(nom="gb23_mar_" + nom, sur=sur, o=f(np.asarray(o, float) / IN), n=f(n), x=f(x), l=l * k / IN, h=h * k / IN, libelle=libelle, ref=ref, **({"image": "gb23_mar_" + image} if image else {}), **{"forme": "rect", **q}))


# ------------------------------------------------------------------ capot
for c, let, mot in ((1, "g", "gauche"), (-1, "d", "droit")):
    _pose("logo_" + let, "CAR_CAPOT", (c * 218.0, 397.0, 221.0), FLANC[c], "Logo Guinault du flanc %s du capot : encre bleue sur la peinture" % mot, "[F] motif et place ; 187 mm de large", image="logo")
    _pose("noire_" + let, "CAR_CAPOT", (c * 218.0, 250.0, 150.0), FLANC[c], "Plaque noire « GB2/3 POWER UNIT 28 V DC 3 kVA / 400 Hz », flanc %s" % mot, "[F] ; hauteur rétablie (la planche de la personne l'écrase)", image="noire")
_pose("blanche_nez", "CAR_CAPOT", nez(513.0), NEZ, "Plaque d'identité blanche et bleue du nez du capot", "[F] motif ; [P] une plaque claire au même endroit", image="blanche", k=1.4)
_pose("warning_capot", "CAR_CAPOT", (0.0, 597.0, 162.0), DESSUS_D, "« WARNING ELECTRICAL HAZARD » sur le dessus du capot, lu depuis le côté du pupitre", "[F] place, taille et sens de lecture", image="warning", k=.65)
_pose("levage", "CAR_CAPOT", (55.0, 597.0, 205.0), DESSUS_D, "« LIFT HERE » et flèche vers l'anneau de levage, derrière la découpe du capot", "[E] demandé par la fiche")
_pose("gazole", "CAR_CAPOT", (-96.0, 597.0, 330.0), DESSUS_D, "« DIESEL ONLY », à côté de la découpe par où l'on fait le plein, capot fermé", "[E] demandé par la fiche")

# ------------------------------------------------------------------ grand bac et bac gauche
_pose("blanche_bac_g", "CAR_BAC", (296.0, 738.0, -331.0), FLANC[1], "Plaque d'identité, flanc gauche du grand bac", "[F]", image="blanche", k=.86)
_pose("blanche_bac_d", "CAR_BAC", (-296.0, 738.0, -331.0), FLANC[-1], "Plaque d'identité, flanc droit du grand bac", "[F]", image="blanche", k=.86)
_pose("blanche_bac_av", "CAR_BAC", (0.0, 743.0, -284.0), AVANT, "Plaque d'identité, face avant du grand bac", "[F] ; [P] une petite plaque au même endroit", image="blanche", k=.94)
_pose("warning", "CAR_BAC", (0.0, 666.0, -631.0), ARRIERE, "« WARNING ELECTRICAL HAZARD », face arrière du grand bac", "[F]")
_pose("28v", "CAR_BAC", (-135.0, 616.0, -631.0), ARRIERE, "« 28 V DC », juste au-dessus de la sortie du câble", "[F]")
_pose("constructeur", "CAR_BAC", (-150.0, 692.0, -631.0), ARRIERE, "Plaque du constructeur, valeurs de sa fiche technique ; numéro de série et année laissés vides", "[R] valeurs ; place [E]")
_pose("115v", "CAR_BAC_G", (297.0, 428.0, -140.0), FLANC[1], "« 115 V AC 400 Hz », flanc du bac du câble alternatif", "[E] demandé par la fiche")

# ------------------------------------------------------------------ batterie
_pose("batterie", "CHA_BATTERIE", (-176.8, 235.0, -470.5), FLANC[-1], "« BATTERY DC / STARTER BATTERY », face droite de la batterie, sous la sangle", "[F] ; ramenée de 124 à 108 mm : place entre les deux nervures", k=.87)
_pose("acide", "CHA_BATTERIE", (-176.8, 188.0, -437.6), FLANC[-1], "Mise en garde : acide de la batterie, devant la sangle", "[P] une petite étiquette claire sous la grande ; texte [E]", k=.78)

# ------------------------------------------------------------------ moteur et alternateur
_pose("reservoir", "MOT_RESERVOIR", (-18.0, 475.5, 405.0), AVANT, "Décalcomanie du réservoir « DIESEL 15LD 315 », sans logo de marque", "[P] creux de la face avant ; texte de la fiche", pas=(1.2, .6))
_pose("moteur", "MOT_FILTRE_AIR", (-185.4, 417.0, 220.5), FLANC[-1], "Plaque du moteur : type, cylindrée, régime ; numéro laissé vide", "[R] valeurs ; place [E]")
_pose("chaud", "MOT_POT", (182.0, 458.0, 265.5), ((1.0, .044, 0), (0, 0, -1)), "« CAUTION HOT SURFACE » entre deux nervures du protège-pot", "[E] demandé par la fiche", pas=(9, 9))
_pose("lanceur", "MOT_LANCEUR", (-19.0, 312.0, 406.0), AVANT, "Sens de tirage du lanceur : la flèche montre la poignée", "[E] demandé par la fiche", pas=(9, 9))
_pose("alternateur", "MOT_ALTERNATEUR", (-98.2, 275.0, -46.0), FLANC[-1], "Plaque de l'alternateur AB100", "[R] valeurs ; place [E], sur la plaque rivée du module moteur", plat="mediane", pas=(9, 9))
_pose("masse", "MOT_PLATINE", (-152.0, 130.0, 152.0), DESSUS_D, "Borne de masse : symbole de terre à côté de la tresse", "[E] demandé par la fiche")
_pose("warning_boite", "MOT_BOITIER_AR", (-5.0, 232.0, -167.4), ARRIERE, "« WARNING ELECTRICAL HAZARD » sur la boîte de raccordement de l'alternateur", "[E]", image="warning", k=.6)


def pieces():
    return []
