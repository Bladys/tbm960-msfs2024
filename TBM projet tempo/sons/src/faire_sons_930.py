# -*- coding: utf-8 -*-
"""Deuxième jeu de sons du TBM 960 : boucles de régime tirées des captures du TBM 930 (prises_930.py) et bande de démarrage de l'utilisateur (bande_demarrage.py), le reste comme faire_sons.py.

    venv\\Scripts\\python.exe -X utf8 sons\\src\\faire_sons_930.py            écrit sons\\sortie\\sound_930
    venv\\Scripts\\python.exe -X utf8 sons\\src\\faire_sons_930.py simuler    calcule le mélange et le compare aux films

Dans l'archive, le volume ne suivait que les tours de l'hélice, qui restent à 1 925 tr/min de l'approche au décollage.
Ici : prise « ralenti » selon les tours, prise « intermédiaire » à 1 925 tr/min sans charge, prise « pleine puissance » selon le couple.
"""
import os
import sys

import bande_demarrage
import faire_sons as F
import moteur_sons
import prises_930
from faire_sons import AVANT, DEMARREUR, DROITE, FLAMME, GAUCHE, LANCEE, M, MANETTE, NG, NP, PERMANENT, PREREGLAGE, VARIABLE, couple, fondu, loin, rapport, son

SORTIE = os.path.join(os.path.dirname(F.ICI), "sortie", "sound_930")
PAQUET = "Rays_TBM960_930"
R = {n: p[1] for n, p in prises_930.PRISES.items()}
moteur_sons.FABRIQUE.update(prises_930.FABRIQUE)
moteur_sons.FABRIQUE.update(bande_demarrage.FABRIQUE)

# les deux voies d'une prise partent ensemble : on ne fait pas tourner ces boucles une par une
_fabriquer, _calme, _nom = F.fabriquer, F.debut_calme, [""]


def _fab(nom):
    _nom[0] = nom
    return _fabriquer(nom)


F.fabriquer = _fab
F.debut_calme = lambda x: x if _nom[0].startswith("p_") else _calme(x)


def paire(base, prise, volume, regime=None, slots=None):
    """Une prise de la cabine : voie gauche dans l'oreille gauche, voie droite dans la droite. Le niveau donné est celui des deux ensemble.
    slots : deux emplacements libres pour une prise qui ne joue qu'hélice lancée (LANCEE)."""
    v, points = volume
    points = [(x, None if n is None else n - 3.0) for x, n in points]
    return [son(VARIABLE if slots else PREREGLAGE, slots[i] if slots else "Propeller", base + s, "Inside", (NP, rapport(prise)), (v, points), regime=regime, **(LANCEE if slots else M), **fondu(0.8), **PERMANENT, **cote)
            for i, (s, cote) in enumerate((("_g", GAUCHE), ("_d", DROITE)))]


unite = lambda c: 1925.0 / R["p_int_pui"]


VUE = ("CAMERA STATE", "ENUM", 0)               # 2 : poste de pilotage ; 3 et plus : vues extérieures
DEPART = ("L:1:TBM960_DEPART", "NUMBER", 0)     # mise à 1 par le module HELICE_REGIME, de l'allumage jusqu'au ralenti : jamais quand l'avion apparaît moteur tournant


def bande(slot, fichier, vue, niveau, montee, **a):
    """Un morceau de la bande de démarrage. Il part avec le démarreur ou à l'allumage, une seule fois, et se tait si le moteur s'arrête.
    Un son réservé à une vue est coupé pour de bon quand on en change, essayé dans le jeu. Celui-ci joue donc dans toutes les vues, et son volume suit la vue."""
    v = (VUE, [(0, niveau), (2.4, niveau), (2.6, None), (40, None)] if vue == "Inside" else [(0, None), (2.4, None), (2.6, niveau), (40, niveau)])
    return son(VARIABLE, slot, fichier, "All", volume=v, declencheur=DEPART if montee else DEMARREUR, plages=[(0.5, None)], Continuous="false", BreakOnStop="false", **fondu(0.8), **a)


# cabine : même écart pour les quatre fichiers (-6,5 dB), l'équilibre de la bande est gardé et sa fin tombe au niveau du ralenti ; dehors : -3 dB
REMPLACES = {"dem_ext", "dem_int", "etin_ext", "etin_int", "allum_ext", "allum_int", "flam_ext", "hel_ext_ral", "hel_ext_reg", "hel_ext_cha", "hel_int_ral", "hel_int_reg", "hel_int_cha", "tur_ext", "tur_int", "ech_ext", "gron_int_g", "gron_int_d", "inv_int"}
NOUVEAUX = [
    son(PREREGLAGE, "Propeller", "p_ext_ral", "Outside", (NP, rapport(R["p_ext_ral"])),
        (NP, [(300, None), (500, -38), (700, -32), (900, -28), (1075, -26), (1200, -25.5), (1400, -25), (1650, -28), (1850, None)]), **M, **fondu(0.8), **PERMANENT, **loin(40)),
    son(PREREGLAGE, "Propeller", "p_ext_mid", "Outside", (NP, rapport(R["p_ext_mid"])),
        (NP, [(1250, None), (1450, -30.5), (1650, -25.5), (1900, -23.4), (2050, -23)]), **M, **fondu(0.8), **PERMANENT, **loin(40)),
    son(VARIABLE, "custom_engine_sound_07", "p_ext_pui", "Outside", (NP, rapport(R["p_ext_pui"])),
        couple([(4, None), (10, -32), (20, -27.5), (35, -24.5), (50, -22.8), (75, -21.2), (100, -20.0), (121, -19.4)]), regime=unite, **LANCEE, **fondu(0.8), **PERMANENT, **loin(40)),
    *paire("p_int_ral", R["p_int_ral"], (NP, [(300, None), (500, -44), (700, -38.5), (900, -34.5), (1075, -32), (1200, -31.5), (1400, -30.5), (1650, -33), (1850, None)])),
    *paire("p_int_mid", R["p_int_mid"], (NP, [(1250, None), (1450, -35), (1650, -30), (1900, -27), (2050, -26.5)])),
    *paire("p_int_pui", R["p_int_pui"], couple([(4, None), (10, -34), (20, -29.5), (35, -26.5), (50, -24.4), (75, -22.2), (100, -20.4), (121, -19.6)]), regime=unite, slots=("custom_engine_sound_08", "custom_engine_sound_10")),
    # démarrage : la bande, dedans puis dehors
    bande("custom_engine_sound_04", "b_dem_int_g", "Inside", -29.5, False, **GAUCHE), bande("custom_engine_sound_05", "b_dem_int_d", "Inside", -33.0, False, **DROITE),
    bande("custom_engine_sound_06", "b_mon_int_g", "Inside", -30.3, True, **GAUCHE), bande("custom_misc_sound_12", "b_mon_int_d", "Inside", -31.8, True, **DROITE),
    bande("custom_engine_sound_02", "b_dem_ext", "Outside", -30.6, False, **loin(40)), bande("custom_engine_sound_03", "b_mon_ext", "Outside", -24.9, True, **loin(40)),
    # compresseur : la bande contient le sien. Nos raies à 16 et 20 fois Ng ne servent qu'au-dessus du ralenti, puis à l'arrêt, moteur éteint
    son("AlwaysPlaySounds", "custom_engine_sound_09", "tur_ext", "Outside", (NG, rapport(moteur_sons.NG_TURB)),
        (NG, [(50, None), (58.6, -36), (70, -34), (82, -33), (97, -32), (104, -31.5)]), **PERMANENT, **loin(18), **AVANT),
    son("AlwaysPlaySounds", "custom_sound_09", "tur_int", "Inside", (NG, rapport(moteur_sons.NG_TURB)),
        (NG, [(50, None), (58.6, -45), (70, -43), (82, -42), (104, -40)]), **PERMANENT),
    son(VARIABLE, "custom_misc_sound_09", "tur_ext", "Outside", (NG, rapport(moteur_sons.NG_TURB)),
        (NG, [(4, None), (8, -56), (13, -47), (17, -42), (25, -37), (35, -33.5), (47, -32), (58.6, -33), (104, -31.5)]), declencheur=FLAMME, plages=[(-1, 0.5)], Continuous="true", **fondu(0.5), **PERMANENT, **loin(18), **AVANT),
    son(VARIABLE, "custom_misc_sound_10", "tur_int", "Inside", (NG, rapport(moteur_sons.NG_TURB)),
        (NG, [(4, None), (8, -60), (17, -51), (25, -47), (35, -44), (47, -42), (58.6, -43), (104, -40)]), declencheur=FLAMME, plages=[(-1, 0.5)], Continuous="true", **fondu(0.5), **PERMANENT),
    *[son(VARIABLE, slot, "p_int_inv" + s, "Inside", (NP, rapport(R["p_int_inv"])),
          (NP, [(1150, None), (1350, -37), (1600, -30), (1850, -25), (1950, -24.5)]),
          declencheur=MANETTE, plages=[(-100, -3)], Continuous="true", **fondu(0.6), **PERMANENT, **cote)
      for slot, s, cote in (("custom_engine_sound_12", "_g", GAUCHE), ("custom_engine_sound_01", "_d", DROITE))],
]
F.SONS[:] = NOUVEAUX + [s for s in F.SONS if s["fichier"] not in REMPLACES]
F.NOTES.update({
    **{"b_dem_int" + v: "Bande de démarrage, cabine : démarreur" for v in ("_g", "_d")}, **{"b_mon_int" + v: "Bande de démarrage, cabine : allumage et montée au ralenti" for v in ("_g", "_d")},
    "b_dem_ext": "Bande de démarrage, dehors : démarreur", "b_mon_ext": "Bande de démarrage, dehors : allumage et montée au ralenti",
    "p_ext_ral": "Prise du TBM 930 au ralenti, dehors : volume et hauteur selon le régime", "p_ext_mid": "Prise du TBM 930, régime intermédiaire, dehors : 1 925 tr/min sans charge",
    "p_ext_pui": "Prise du TBM 930 à pleine puissance, dehors : volume selon le couple",
    **{"p_int_" + k + s: t for s in ("_g", "_d") for k, t in (("ral", "Prise du TBM 930 au ralenti, dedans, gauche puis droite"), ("mid", "Prise du TBM 930, régime intermédiaire, dedans, gauche puis droite"),
                                                              ("pui", "Prise du TBM 930 à pleine puissance, dedans, gauche puis droite : volume selon le couple"), ("inv", "Prise du TBM 930 en inversion, dedans, gauche puis droite"))}})
_pris = [s["slot"] for s in F.SONS if s["slot"].startswith("custom_")]
assert len(_pris) == len(set(_pris)) and all(1 <= int(p[-2:]) <= 12 for p in _pris), sorted(_pris)


def ecrire(dossier=SORTIE, paquet=PAQUET):
    sys.path.insert(0, os.path.join(os.path.dirname(F.ICI), "en_jeu", "essai"))
    import paquet_vide
    os.makedirs(dossier, exist_ok=True)
    noms = F.calculer(dossier=dossier)
    t = F.texte_xml(paquet=paquet)
    a = "<!-- TBM 960 : sons fabriqués par synthèse d'après des mesures. Fichier écrit par sons\\src\\faire_sons.py, ne pas le modifier à la main. -->"
    assert t.count(a) == 1
    t = t.replace(a, "<!-- TBM 960, sons du 930 : les fichiers p_ viennent de captures du TBM 930 du simulateur, les fichiers b_ de la bande de démarrage d'un film : à garder pour soi. Fichier écrit par sons\\src\\faire_sons_930.py. -->")
    with open(os.path.join(dossier, "sound.xml"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write(t)
    paquet_vide.ecrire(os.path.join(dossier, paquet + ".PC.PCK"), paquet)
    for f in sorted(os.listdir(dossier)):
        if f.endswith(".wav") and f[:-4] not in noms:
            os.remove(os.path.join(dossier, f))
            print("retiré :", f)


if __name__ == "__main__":
    if "simuler" in sys.argv:
        import simuler
        simuler.main()
    else:
        ecrire()
