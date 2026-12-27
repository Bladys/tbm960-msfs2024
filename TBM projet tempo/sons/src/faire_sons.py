# -*- coding: utf-8 -*-
"""TBM 960 : fabrique tous les sons par synthèse, puis écrit sound.xml et le paquet sonore principal (vide).

    venv\\Scripts\\python.exe -X utf8 sons\\src\\faire_sons.py

Aucun enregistrement n'entre ici. Le moteur et l'hélice suivent les mesures de films.py (hauteurs, durées, niveaux par bande) ;
moteur_sons.py en tire les boucles, petits_sons.py fait le reste (pompe, volets, train, portes, alarmes).

Niveaux : les courbes de volume sont données en sonie DANS LE JEU (LUFS), pour des réglages de son ordinaires. Le jeu baisse
un wav mono de 3,3 LU au ralenti et d'environ 4,8 LU à pleine puissance (mesuré le 24/12/2026) ; le programme en déduit le niveau du wav et les valeurs Output.
Règles vérifiées dans le jeu : volume en puissance (50 = -3 dB), hauteur de 0,3 à 2, paquet sonore principal obligatoire.
"""
import os
import sys
from xml.sax.saxutils import quoteattr

import numpy as np

import moteur_sons
import petits_sons
from commun import db, ecrire_wav, sonie_boucle, sonie_momentanee_max
from moteur_sons import DUREE, NG_DEM, NG_ECH, NG_TURB, NP_LIBRE, NP_SOL, NP_VOL
from outils_sons import adoucir, debut_calme

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(os.path.dirname(ICI), "sortie", "sound")
sys.path.insert(0, os.path.join(os.path.dirname(ICI), "en_jeu", "essai"))
PAQUET = "Rays_TBM960"
JEU = 3.3                  # un wav mono de -20 LUFS sort à -23,3 LUFS dans le jeu
GAIN_GENERAL_DB = 0.0      # à monter ou baisser si TOUT est trop faible ou trop fort

# ========================================================================= réglages
NP, NG = ("PROP RPM", "RPM", 1), ("TURB ENG N1", "PERCENT", 1)
LB_PI = 24.42                                                        # 100 % de couple = 2 442 lb.ft
COUPLE = ("ENG TORQUE", "FOOT POUNDS", 1)                            # la variable en pourcentage traîne de 10 % par seconde dans le jeu
VI, VS = ("AIRSPEED INDICATED", "KNOTS", 0), ("GROUND VELOCITY", "KNOTS", 0)
MANETTE = ("GENERAL ENG THROTTLE LEVER POSITION", "PERCENT", 1)
# Couches qui suivent le couple : seulement helice lancee. Au demarrage, a bas regime, le couple du jeu passe par 15 a 37 % et les reveillait
LANCEE = dict(declencheur=NP, plages=[(900, None)], Continuous="true")
# (GEAR TOTAL PCT EXTENDED vaut 1 train sorti, même demandé en pour cent : mesuré dans le jeu)
TRAIN, VOLET = ("GEAR TOTAL PCT EXTENDED", "PERCENT", 0), ("TRAILING EDGE FLAPS LEFT PERCENT", "PERCENT", 0)
POMPE, DEMARREUR = ("FUELSYSTEM PUMP ACTIVE", "BOOL", 1), ("GENERAL ENG STARTER ACTIVE", "BOOL", 1)
ETINCELLE, FLAMME = ("TURB ENG IS IGNITING", "BOOL", 1), ("GENERAL ENG COMBUSTION", "BOOL", 1)
AVIONIQUE = ("CIRCUIT ON", "BOOL", 4)                                # circuit.4 de systems.cfg


def rapport(v0):
    """Hauteur exactement proportionnelle au régime, dans les limites du simulateur."""
    return [(0.3 * v0, 0.3), (2.0 * v0, 2.0)]


def couple(points):
    return (COUPLE, [(c * LB_PI, n) for c, n in points])


def son(section, slot, fichier, vue="All", hauteur=None, volume=None, niveau=None, regime=None, **attributs):
    """volume : (variable, [(valeur, LUFS dans le jeu ou None pour le silence)]) ; niveau : LUFS fixe, sans courbe.
    regime : hauteur supposée pour régler le volume quand les deux courbes suivent des variables différentes."""
    unique = slot.endswith("_TOUCHDOWN") or attributs.get("Continuous") == "false"
    return dict(section=section, slot=slot, fichier=fichier, vue=vue, hauteur=hauteur, volume=volume,
                niveau=niveau, regime=regime, unique=unique, attributs=attributs)


M = dict(EngineIndex="1")
PERMANENT = dict(MuteOnVPChange="true")          # muet plutôt qu'arrêté quand on change de vue
PRES = dict(FullScaleDistance="8")               # petits bruits : entendus en cabine et tout près de l'avion
AVANT = dict(ConeHeading="0", InsideConeAngle="150", OutsideConeAngle="280", OutsideConeVolume="9600")
ARRIERE = dict(ConeHeading="180", InsideConeAngle="150", OutsideConeAngle="280", OutsideConeVolume="9600")


# Essayé dans le jeu : -10000 et 10000 envoient le son dans une seule oreille. Deux bruits différents donnent la largeur de la cabine
GAUCHE, DROITE = dict(Panning="-10000"), dict(Panning="10000")


def loin(m):
    return dict(FullScaleDistance=str(m))


def fondu(s):
    return dict(FadeOutType="2", FadeOutTime="%.1f" % s)


TOUJOURS, PREREGLAGE, VARIABLE = "AlwaysPlaySounds", "EngineSoundPresets", "SimVarSounds"
SONS = [
    # ---- hélice : trois couches. Ralenti et roulage selon le régime ; 1 925 tr/min sans charge selon le régime ; charge selon le couple
    son(TOUJOURS, "custom_engine_sound_01", "hel_ext_ral", "Outside", (NP, rapport(NP_SOL)),
        (NP, [(300, None), (500, -39), (700, -33), (900, -29.5), (1075, -27.5), (1200, -27), (1400, -27), (1650, -30), (1850, None)]), **PERMANENT, **loin(40)),
    son(TOUJOURS, "custom_engine_sound_02", "hel_ext_reg", "Outside", (NP, rapport(NP_VOL)),
        (NP, [(1250, None), (1450, -32), (1650, -27.5), (1900, -25.5), (2050, -25)]), **PERMANENT, **loin(40)),
    son(VARIABLE, "custom_engine_sound_07", "hel_ext_cha", "Outside", (NP, rapport(NP_VOL)),
        couple([(4, None), (10, -31), (20, -26.4), (35, -24), (50, -22.6), (75, -21.6), (100, -20.8), (121, -20.3)]), regime=lambda c: 1.0, **LANCEE, **fondu(0.5), **PERMANENT, **loin(40)),
    son(TOUJOURS, "custom_engine_sound_04", "hel_int_ral", "Inside", (NP, rapport(NP_SOL)),
        (NP, [(300, None), (500, -46), (700, -40.5), (900, -37), (1075, -35), (1200, -34.5), (1400, -33.5), (1650, -36), (1850, None)]), **PERMANENT),
    son(TOUJOURS, "custom_engine_sound_05", "hel_int_reg", "Inside", (NP, rapport(NP_VOL)),
        (NP, [(1250, None), (1450, -36), (1650, -31.5), (1900, -29), (2050, -28.5)]), **PERMANENT),
    son(VARIABLE, "custom_engine_sound_08", "hel_int_cha", "Inside", (NP, rapport(NP_VOL)),
        couple([(4, None), (10, -35), (20, -30), (35, -27.2), (50, -25), (75, -22.8), (100, -20.9), (121, -20.3)]), regime=lambda c: 1.0, **LANCEE, **fondu(0.5), **PERMANENT),
    # ---- hélice lente : à la mise en route, à l'arrêt, au vent
    son(TOUJOURS, "custom_sound_07", "hel_lib_ext", "Outside", (NP, rapport(NP_LIBRE)),
        (NP, [(12, None), (40, -56), (110, -46), (200, -41), (400, -37), (700, -35), (950, -38), (1200, None)]), **PERMANENT, **loin(25)),
    son(TOUJOURS, "custom_sound_08", "hel_lib_int", "Inside", (NP, rapport(NP_LIBRE)),
        (NP, [(12, None), (40, -62), (110, -53), (200, -48), (400, -44), (700, -42), (950, -45), (1200, None)]), **PERMANENT),
    # ---- générateur de gaz : toujours là, il porte la montée et la descente en régime
    son(TOUJOURS, "custom_engine_sound_09", "tur_ext", "Outside", (NG, rapport(NG_TURB)),
        (NG, [(4, None), (8, -56), (13, -47), (17, -42), (25, -37), (35, -33.5), (47, -31), (58.6, -30.5), (82, -29.2), (97, -28), (104, -27.5)]),
        **PERMANENT, **loin(18), **AVANT),
    son(TOUJOURS, "custom_engine_sound_10", "tur_int", "Inside", (NG, rapport(NG_TURB)),
        (NG, [(4, None), (8, -60), (17, -51), (25, -47), (35, -44), (47, -41), (58.6, -39), (82, -38), (104, -36)]), **PERMANENT),
    # ---- flamme : ces deux sons ne jouent que moteur allumé, donc ils apparaissent d'un coup, comme sur le film
    son(PREREGLAGE, "Combustion", "ech_ext", "Outside", (NG, [(17, 0.80), (60, 1.0), (100, 1.12)]),
        (NG, [(9, None), (13, -37), (16, -33), (20, -32), (30, -31), (45, -30.5), (58.6, -31), (75, -29.7), (82, -28.4), (89, -27.2), (93, -26.6), (97, -25.9), (104, -25.1)]),
        **M, **fondu(0.6), **PERMANENT, **loin(35), **ARRIERE),
    son(PREREGLAGE, "Combustion", "flam_ext", "Outside", volume=(NG, [(9, None), (13, -38), (16, -33), (20, -32), (30, -31.5), (45, -31.5), (52, -34), (58.6, -38), (75, -44), (85, None)]),
        **M, **fondu(0.4), **PERMANENT, **loin(20)),
    *[son(PREREGLAGE, "Combustion", f, "Inside", (NG, [(17, 0.80), (60, 1.0), (100, 1.12)]),
          (NG, [(9, None), (13, -45), (16, -41.5), (25, -39), (35, -38), (45, -38), (58.6, -39), (75, -36.7), (82, -35), (89, -32.2), (93, -30.9), (97, -29.8), (104, -29)]),
          **M, **fondu(0.6), **PERMANENT, **cote) for f, cote in (("gron_int_g", GAUCHE), ("gron_int_d", DROITE))],
    # ---- mise en route
    son(VARIABLE, "custom_misc_sound_09", "etin_ext", "Outside", niveau=-45, declencheur=ETINCELLE, plages=[(0.5, None)], Continuous="true", **fondu(0.1), **PERMANENT, **loin(10)),
    son(VARIABLE, "custom_misc_sound_10", "etin_int", "Inside", niveau=-52, declencheur=ETINCELLE, plages=[(0.5, None)], Continuous="true", **fondu(0.1), **PERMANENT),
    son(VARIABLE, "custom_engine_sound_03", "dem_ext", "Outside", (NG, rapport(NG_DEM)),
        (NG, [(0, None), (1.5, -52), (4, -44), (7, -40), (12, -37.5), (17, -37), (30, -37.5), (47, -41)]),
        declencheur=DEMARREUR, plages=[(0.5, None)], Continuous="true", **fondu(1.0), **PERMANENT, **loin(20)),
    son(VARIABLE, "custom_engine_sound_06", "dem_int", "Inside", (NG, rapport(NG_DEM)),
        (NG, [(0, None), (1.5, -52), (4, -46.5), (7, -43), (12, -41), (17, -40.5), (30, -41.5), (47, -44.5)]),
        declencheur=DEMARREUR, plages=[(0.5, None)], Continuous="true", **fondu(1.0), **PERMANENT),
    # (courbe selon Ng : muets si l'avion apparaît moteur tournant)
    son(VARIABLE, "custom_misc_sound_11", "allum_ext", "Outside", volume=(NG, [(5, None), (10, -31.5), (28, -31.5), (42, None)]),
        declencheur=FLAMME, plages=[(0.5, None)], Continuous="false", **loin(35)),
    son(VARIABLE, "custom_misc_sound_12", "allum_int", "Inside", volume=(NG, [(5, None), (10, -35), (28, -35), (42, None)]),
        declencheur=FLAMME, plages=[(0.5, None)], Continuous="false"),
    # ---- inversion : manette derrière le ralenti
    son(VARIABLE, "custom_engine_sound_11", "inv_ext", "Outside", (NP, rapport(NP_VOL)),
        (NP, [(1150, None), (1350, -30), (1600, -23), (1850, -18), (1950, -17.5)]),
        declencheur=MANETTE, plages=[(-100, -3)], Continuous="true", **fondu(0.6), **PERMANENT, **loin(45)),
    son(VARIABLE, "custom_engine_sound_12", "inv_int", "Inside", (NP, rapport(NP_VOL)),
        (NP, [(1150, None), (1350, -34), (1600, -27), (1850, -22), (1950, -21.5)]),
        declencheur=MANETTE, plages=[(-100, -3)], Continuous="true", **fondu(0.6), **PERMANENT),
    # ---- poste de pilotage
    son(VARIABLE, "custom_misc_sound_01", "ventilo_int", "Inside", niveau=-46, declencheur=AVIONIQUE, plages=[(0.5, None)], Continuous="true", **fondu(1.5), **PERMANENT),
    son(VARIABLE, "custom_sound_05", "alarme_decrochage", "Inside", niveau=-19, declencheur=("STALL WARNING", "BOOL", 0), plages=[(0.5, None)], Continuous="true", **fondu(0.1)),
    son(VARIABLE, "custom_sound_06", "alarme_survitesse", "Inside", niveau=-20, declencheur=("OVERSPEED WARNING", "BOOL", 0), plages=[(0.5, None)], Continuous="true", **fondu(0.1)),
    # ---- sol
    son("GroundSounds", "GROUND_ROLL", "roulement_int", "Inside", (VS, [(0, 0.6), (120, 1.4)]),
        (VS, [(0.5, None), (4, -46), (12, -40), (30, -34), (60, -30), (90, -27.5), (130, -26)]), **fondu(0.3), **PERMANENT),
    son("GroundSounds", "GROUND_ROLL", "roulement_ext", "Outside", (VS, [(0, 0.6), (120, 1.4)]),
        (VS, [(0.5, None), (4, -47), (12, -42), (30, -36), (60, -32), (90, -30), (130, -28.5)]), **fondu(0.3), **PERMANENT, **loin(15)),
    # (volume selon la vitesse : muet à l'arrêt, donc pas de choc quand l'avion apparaît sur le parking)
    son("GroundSounds", "LEFT_TOUCHDOWN", "toucher_gauche", volume=(VS, [(5, None), (30, -32), (65, -25.5)]), **loin(15)),
    son("GroundSounds", "RIGHT_TOUCHDOWN", "toucher_droit", volume=(VS, [(5, None), (30, -32), (65, -25.5)]), **loin(15)),
    son("GroundSounds", "CENTER_TOUCHDOWN", "toucher_avant", volume=(VS, [(5, None), (30, -34), (65, -28)]), **loin(15)),
    # ---- vent
    *[son(VARIABLE, slot, f, "Inside", (VI, [(50, 0.8), (266, 1.2)]),
          (VI, [(30, None), (60, -51), (90, -45), (130, -39), (170, -34.5), (210, -31.5), (266, -28.5)]),
          declencheur=VI, plages=[(25, None)], Continuous="true", **fondu(0.5), **PERMANENT, **cote)
      for slot, f, cote in (("custom_misc_sound_02", "vent_int_g", GAUCHE), ("custom_misc_sound_08", "vent_int_d", DROITE))],
    son(VARIABLE, "custom_misc_sound_03", "vent_ext", "Outside", (VI, [(50, 0.8), (266, 1.2)]),
        (VI, [(30, None), (60, -46), (90, -40), (130, -35), (170, -31), (210, -28.5), (266, -26)]),
        declencheur=VI, plages=[(25, None)], Continuous="true", **fondu(0.5), **PERMANENT, **loin(30)),
    # ---- mécanismes
    son(VARIABLE, "custom_misc_sound_04", "pompe_carburant", niveau=-45, declencheur=POMPE, plages=[(0.5, None)], Continuous="true", **fondu(0.3), **PRES),
    son(VARIABLE, "custom_misc_sound_05", "volets_moteur", niveau=-35, declencheur=VOLET, plages=[], Continuous="true", ContinuousStopDelay="0.25", **fondu(0.3), **PRES),
    son(VARIABLE, "custom_misc_sound_06", "train_mouvement", niveau=-27, declencheur=TRAIN, plages=[(0.002, 0.998)], Continuous="true", **fondu(0.3), **PRES),
    son(VARIABLE, "custom_misc_sound_07", "train_verrou", niveau=-25, declencheur=TRAIN, plages=[(0.0005, 0.025), (0.975, 0.9995)], Continuous="false", BreakOnStop="true", **PRES),
]
for indice, nom_porte, numero in ((0, "cabine", 1), (1, "pilote", 3)):
    OUVERTE = ("INTERACTIVE POINT OPEN", "PERCENT OVER 100", indice)
    BUT = ("INTERACTIVE POINT GOAL", "PERCENT OVER 100", indice)
    SONS.append(son(VARIABLE, "custom_sound_%02d" % numero, "porte_ouverture", niveau=-35, declencheur=OUVERTE, plages=[(0.003, None)],
                    condition=(BUT, (0.5, None)), Continuous="false", BreakOnStop="true", note="Porte " + nom_porte + " : ouverture", **PRES))
    SONS.append(son(VARIABLE, "custom_sound_%02d" % (numero + 1), "porte_fermeture", niveau=-33, declencheur=OUVERTE, plages=[(0.003, 0.05)],
                    condition=(BUT, (-1, 0.5)), Continuous="false", BreakOnStop="true", note="Porte " + nom_porte + " : fermeture", **PRES))

# Le jeu n'a que 12 emplacements par famille (01 à 12, essayé le 24/12/2026) : au-delà, le son reste muet sans aucun message
_pris = [s["slot"] for s in SONS if s["slot"].startswith("custom_")]
assert len(_pris) == len(set(_pris)) and all(1 <= int(p[-2:]) <= 12 for p in _pris), sorted(_pris)

NOTES = {
    "hel_ext_ral": "Hélice au ralenti et au roulage, dehors : 5 pales, volume et hauteur selon le régime",
    "hel_ext_reg": "Hélice à 1 925 tr/min sans charge, dehors", "hel_ext_cha": "Hélice chargée, dehors : volume selon le couple",
    "hel_int_ral": "Hélice au ralenti et au roulage, dedans", "hel_int_reg": "Hélice à 1 925 tr/min sans charge, dedans",
    "hel_int_cha": "Hélice chargée, dedans : volume selon le couple",
    "hel_lib_ext": "Hélice lente, dehors : mise en route et arrêt", "hel_lib_int": "Hélice lente, dedans",
    "tur_ext": "Générateur de gaz, dehors : raies à 16 et 20 fois Ng", "tur_int": "Générateur de gaz, dedans : raies à 3, 5 et 8 fois Ng",
    "ech_ext": "Flamme et échappement, dehors : seulement moteur allumé", "gron_int_g": "Grondement du moteur, dedans, à gauche puis à droite : seulement moteur allumé", "gron_int_d": "Grondement du moteur, dedans, à gauche puis à droite : seulement moteur allumé",
    "flam_ext": "Sifflement de la flamme pendant la mise en route, dehors",
    "etin_ext": "Bougies : une étincelle toutes les 0,28 s, dehors", "etin_int": "Bougies, dedans",
    "dem_ext": "Démarreur, dehors : raie à 9,64 fois Ng", "dem_int": "Démarreur, dedans",
    "allum_ext": "La flamme prend, dehors", "allum_int": "La flamme prend, dedans",
    "inv_ext": "Inversion, dehors", "inv_int": "Inversion, dedans", "ventilo_int": "Ventilation de l'avionique",
    "alarme_decrochage": "Décrochage : deux coups et vibreur de manche, sans voix", "alarme_survitesse": "Survitesse : trois notes, sans voix",
    "roulement_int": "Roulement, dedans", "roulement_ext": "Roulement, dehors", "toucher_gauche": "Toucher, roue gauche", "toucher_droit": "Toucher, roue droite",
    "toucher_avant": "Toucher, roue avant", "vent_int_g": "Vent relatif, dedans, à gauche puis à droite", "vent_int_d": "Vent relatif, dedans, à gauche puis à droite", "vent_ext": "Vent relatif, dehors",
    "pompe_carburant": "Pompe électrique auxiliaire (Pump.1)", "volets_moteur": "Volets : sans plage, le son joue tant que la valeur change",
    "train_mouvement": "Train en mouvement", "train_verrou": "Verrous du train, à chaque bout de la course",
}
SECTIONS = [TOUJOURS, PREREGLAGE, "MiscellaneousSounds", "GroundSounds", VARIABLE]


# ======================================================================== fabrication
def fabriquer(nom):
    f = moteur_sons.FABRIQUE.get(nom) or getattr(petits_sons, nom)
    return f()


def calculer(ecrire=True, dossier=SORTIE):
    """Fabrique chaque wav, règle son niveau et rend les valeurs Output des courbes de volume."""
    fichiers, sons_wav = {}, {}
    for s in SONS:
        fichiers.setdefault(s["fichier"], []).append(s)
    total = 0
    print("%-20s %6s %8s %7s %12s" % ("fichier", "s", "octets", "crête", "LUFS jeu max"))
    for nom, entrees in fichiers.items():
        brut = fabriquer(nom)
        if not entrees[0]["unique"]:
            brut = brut - np.mean(brut)
            brut = brut if nom.startswith("alarme") else debut_calme(brut)

        def mesurer(h=1.0):
            return sonie_momentanee_max(brut) if entrees[0]["unique"] else sonie_boucle(brut, h)
        besoins = []                                  # (entrée, n° du point, gain en puissance)
        for e in entrees:
            if e["volume"] is None:
                besoins.append((e, None, 10 ** ((e["niveau"] + JEU - mesurer()) / 10)))
                continue
            var, points = e["volume"]
            for i, (v, cible) in enumerate(points):
                if e["regime"]:
                    h = e["regime"](v)
                else:
                    h = np.interp(v, *np.array(e["hauteur"][1], float).T) if e["hauteur"] else 1.0
                besoins.append((e, i, 0.0 if cible is None else 10 ** ((cible + JEU - mesurer(h)) / 10)))
        fort = max(g for _, _, g in besoins)
        x = adoucir(brut * np.sqrt(fort) * 10 ** (GAIN_GENERAL_DB / 20))
        for e, i, g in besoins:
            if i is not None:
                e.setdefault("sorties", {})[i] = 100.0 * g / fort
        sons_wav[nom] = x
        if ecrire:
            ecrire_wav(os.path.join(dossier, nom + ".wav"), x)
        total += 44 + 2 * x.size
        forts = [p[1] for e in entrees if e["volume"] for p in e["volume"][1] if p[1] is not None]
        print("%-20s %6.2f %8d %6.1f  %9.1f" % (nom, x.size / 44100, 44 + 2 * x.size, db(np.max(np.abs(x))), max(forts) if forts else entrees[0]["niveau"]))
    print("%d fichiers, %.1f Mo" % (len(fichiers), total / 1e6))
    return sons_wav


# ================================================================================ xml
def var(v):
    if v[0].startswith("L:1:"):                      # variable du modèle, propre à cet avion
        return 'LocalVarEX1="%s"' % v[0][4:]
    return 'SimVar="%s" Units="%s" Index="%d"' % v


def nombre(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def plage(bas, haut):
    a = [] if bas is None else ['LowerBound="%s"' % nombre(bas)]
    a += [] if haut is None else ['UpperBound="%s"' % nombre(haut)]
    return "<Range %s/>" % " ".join(a)


def texte_xml(paquet=PAQUET, noms=None, sons=None, en_plus=()):
    """noms : autre nom de fichier pour chaque son (essais dans le jeu) ; en_plus : {section: [lignes]} ajoutées."""
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         "<!-- TBM 960 : sons fabriqués par synthèse d'après des mesures. Fichier écrit par sons\\src\\faire_sons.py, ne pas le modifier à la main. -->",
         '<SoundInfo Version="1.0">',
         "\t<!-- Sans ce paquet principal, le jeu ne joue aucun des wav -->",
         "\t<WwisePackages>", '\t\t<MainPackage Name="%s"/>' % paquet, "\t</WwisePackages>"]
    for section in SECTIONS:
        L.append("\t<%s>" % section)
        dernier = None
        for s in [s for s in (sons or SONS) if s["section"] == section]:
            a = dict(s["attributs"])
            declencheur, plages, cond = a.pop("declencheur", None), a.pop("plages", []), a.pop("condition", None)
            note = a.pop("note", None) or NOTES[s["fichier"]]
            if note != dernier:
                L.append("\t\t<!-- %s -->" % note)
                dernier = note
            t = '\t\t<Sound WwiseData="false" WwiseEvent=%s FileName=%s ViewPoint=%s' % (
                quoteattr(s["slot"]), quoteattr((noms or {}).get(s["fichier"], s["fichier"])), quoteattr(s["vue"]))
            if declencheur:
                t += " " + var(declencheur)
            t += "".join(" %s=%s" % (k, quoteattr(v)) for k, v in a.items())
            corps = [plage(*p) for p in plages]
            if cond:
                corps += ["<Requires %s>" % var(cond[0]), "\t" + plage(*cond[1]), "</Requires>"]
            if s["hauteur"]:
                corps += ["<PitchCurve %s>" % var(s["hauteur"][0])]
                corps += ['\t<Point SimValue="%s" Output="%s"/>' % (nombre(v), nombre(h)) for v, h in s["hauteur"][1]]
                corps += ["</PitchCurve>"]
            if s["volume"]:
                corps += ["<VolumeCurve %s>" % var(s["volume"][0])]
                corps += ['\t<Point SimValue="%s" Output="%s"/>' % (nombre(v), nombre(s["sorties"][i])) for i, (v, _) in enumerate(s["volume"][1])]
                corps += ["</VolumeCurve>"]
            L.append(t + ("/>" if not corps else ">"))
            if corps:
                L += ["\t\t\t" + c for c in corps] + ["\t\t</Sound>"]
        L += dict(en_plus).get(section, [])
        L.append("\t</%s>" % section)
    L.append("</SoundInfo>")
    return "\n".join(L) + "\n"


def main():
    import paquet_vide
    os.makedirs(SORTIE, exist_ok=True)
    noms = calculer()
    with open(os.path.join(SORTIE, "sound.xml"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write(texte_xml())
    paquet_vide.ecrire(os.path.join(SORTIE, PAQUET + ".PC.PCK"), PAQUET)
    for f in sorted(os.listdir(SORTIE)):              # un ancien wav qui ne sert plus ne doit pas rester
        if f.endswith(".wav") and f[:-4] not in noms:
            os.remove(os.path.join(SORTIE, f))
            print("retiré :", f)


if __name__ == "__main__":
    main()
