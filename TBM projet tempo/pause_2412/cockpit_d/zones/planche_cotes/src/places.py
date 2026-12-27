# -*- coding: utf-8 -*-
"""places.py : liste des pieces, avec leur code, leur famille et leur place (u, v en mm sur la tole). Sources dans plan.py ; [E] : estime."""
import pieces as P, familles as F, lettres
from structure import vc
N, V = "bas", "colonne"
VIS_HEX = [(N, u, v) for u, v in ((-547, 54.1), (-547, 27), (-382.2, 54.1), (-382.2, 27), (-547.2, 8.5), (-547.6, -58.2), (-382.2, 8.3), (-382.6, -58.3), (-258.3, 40.3), (-199.3, 40.0), (-258.3, -40.0), (-198.9, -39.7), (-182.7, 52.6), (-123.7, 52.6), (-182.9, -57.1), (-123.4, -57.1), (396.8, 51.6), (396.6, -56.6), (545, -57.0))] + [(V, u, v) for u, v in ((-506.8, 67.8), (-548.7, -101.6), (-501.5, -101.6), (506.4, 66.7), (547.6, -102.3), (500.8, -102.0))]
VIS_CROIX = [(N, u, v) for u, v in ((-362.1, 52.6), (-276.4, 52.4), (-362.9, -56.75), (-276.1, -56.75), (279.4, 51.6), (376.2, 51.6), (279.4, -57.2), (375.8, -57.2))]
AUTO3 = dict(BLANC="blanc", BLEU="bleu", VERT="vert", ROUGE="rouge")


# boutons qui tournent et qui s'enfoncent aussi : noeud -> (plan, nom de la position enfoncee, course mm)
APPUIS = {"GAU_002": (V, "STD", -.8), "DRO_005": (V, "STD", -.8), "CEN_033_PETIT": (N, "POUSSE", -.6), "CEN_037_PETIT": (N, "POUSSE", -.6), "CEN_035": (N, "POUSSE", -.6), "CEN_039": (N, "POUSSE", -.6)}


def liste():
    """(code, famille, plan, u, v, options de pose)"""
    rond = lambda *c: P.poussoir_rond(10.4, 7.4, 1.5, .9, c); L = []
    
    def a(code, fam, pl, u, v, **k):                     # un voyant d'une seule couleur s'appelle <code>_LUM
        if len(fam.lum) == 1: k = dict(k, noms={**{"LUM_" + c: code + "_LUM" for c in fam.lum}, **k.get("noms", {})})
        q = {c: lettres.TEINTE[c] for c in fam.lum if c in lettres.TEINTE}      # les mots sont decoupes dans la maille : une cellule de couleur unie suffit
        if q: k = dict(k, cellule={**q, **k.get("cellule", {})})
        L.append((code, fam, pl, u, v, k))

    # colonne gauche
    a("GAU_001", F.secours_affichage(), V, -511.1, 33.1); a("GAU_002", P.bouton_molete(14.6, 16.0, .7, 30, False), V, -516.6, -1.8, positions={"REPOS": 0, "CRAN": 10}); a("GAU_012", rond("BLANC", "VERT"), V, -523.8, -41.8); a("GAU_003", rond("BLANC", "VERT"), V, -524.2, -83.4)
    # plaque HOUR METER
    a("GAU_038", F.capot("noir_satin", {"OFF": (0, -3.3), "ON": (0, 3.3)}, "face_claire", nom="ANCILL"), N, -525.1, 35.2, noms={"CAPOT": "GAU_039", "FIXE": "GAU_038_FIXE"}); a("GAU_014", rond(), N, -493.5, 38.8); a("GAU_016", F.capot("noir_satin", {"MICRO": (.6, 3.3), "MASK": (.6, -3.3)}, "face_claire", nom="MICRO", tete=-1), N, -405.1, 35.4, noms={"CAPOT": "GAU_017", "FIXE": "GAU_016_FIXE"})
    # plaque DE ICE SYSTEM
    a("GAU_018", rond("BLANC", "VERT"), N, -538.6, -26.4); a("GAU_019", F.poussoir_carre({"MAN": (0, 3.4), "AUTO": (0, -3.4)}), N, -517.25, -26.5); a("GAU_020", F.poussoir_carre({"ON_VERT": (-3.4, 3.4), "ON_BLEU": (3.4, 3.4), "OFF": (0, -3.4)}), N, -494.2, -26.5)
    a("GAU_021", rond("BLANC", "BLEU", "VERT", "ROUGE"), N, -472.7, -26.5); a("GAU_022", rond("BLANC", "BLEU", "VERT", "ROUGE"), N, -450.9, -26.5); a("GAU_023", rond("BLANC", "BLEU", "VERT"), N, -428.9, -26.5); a("GAU_024", F.poussoir_carre({"ON": (0, 3.4), "OFF": (0, -3.4)}), N, -400.2, -26.5)
    # platine du train
    f = lambda: F.voyant_plat(11.8, 11.8, "VERT"); a("GAU_025", f(), N, -239.4, 31.0, cellule={"VERT": "TRAIN_N"}); a("GAU_026", f(), N, -248.6, 18.2, cellule={"VERT": "TRAIN_L"}); a("GAU_027", f(), N, -230.4, 18.1, cellule={"VERT": "TRAIN_R"}); a("GAU_028", F.voyant_plat(26.6, 10.0, "ROUGE", False), N, -239.4, 3.9, cellule={"ROUGE": "GEAR_UNSAFE"})
    a("GAU_029", F.levier_train(), N, -211.8, -28.2, noms={"LUM_AMBRE": "GAU_030_LUM"}); a("GAU_031", F.poussoir_metal(), N, -229.6, -15.2); a("GAU_032", F.poussoir_metal(), N, -229.6, -35.4)
    # PRESSURIZATION, ECS
    a("CEN_040", F.capot("rouge_dump", {"NORM": (.3, 3.2), "DUMP": (.3, -3.2)}, "face_grise", 21.2, 22.2, nom="DUMP"), N, -168.8, 27.8, noms={"CAPOT": "CEN_041", "FIXE": "CEN_040_FIXE"}); a("CEN_042", F.levier_bleed(), N, -131.8, 28.2)
    a("CEN_043", F.rotacteur({"OFF": 180, "AUTO": 249, "V1": 304, "V2": 358, "V3": 411, "V4": 480}), N, -169.7, -17.4); a("CEN_044", F.rotacteur({"FROID": -132, "MILIEU": 0, "CHAUD": 135}), N, -136.2, -18.0); a("CEN_045", rond("BLANC", "VERT"), N, -169.7, -51.0); a("CEN_046", rond("BLANC", "VERT"), N, -136.2, -51.1)
    # controleurs tactiles : u du bord gauche du cadre
    for g, c in ((-17.8, ("CEN_033", "CEN_034", "CEN_035")), (174.2, ("CEN_037", "CEN_038", "CEN_039"))):
        a(c[0], P.bouton_double(18.4, 8.0, 12.4, 8.0, 40, 28), N, g + 78.3, 32.0, noms={"EXT": c[0], "INT": c[0] + "_PETIT"}, positions={"REPOS": 0, "CRAN": 15}); a(c[2], P.bouton_simple(11.4, 12.0, 28), N, g + 78.3, -36.2, positions={"REPOS": 0, "CRAN": 15})
        for i, v in enumerate((9.7, -3.65, -17.0)): a("%s_%02d" % (c[1], i + 1), P.touche(14.2, 10.0, 1.8, 1.5, .8, .15), N, g + 78.1, v)
    # a droite
    a("DRO_004", F.secours_affichage(), V, 510.3, 32.0); a("DRO_005", P.bouton_molete(14.6, 16.0, .7, 30, False), V, 515.8, -3.6, positions={"REPOS": 0, "CRAN": 10}); a("DRO_009_01", F.usb_a(), N, 450.0, -25.4); a("DRO_009_02", F.usb_c(), N, 450.0, -37.0)
    # dessous
    a("GAU_035", F.usb_a(), "fond", -294.8, -259.8); a("GAU_036", F.casque(), "poche", 0, 0); a("DRO_007", F.ram_air(), "fond", 322.5, -280.4, noms={"VERROU": "DRO_008", "FIXE": "DRO_007_FIXE"})
    return L
