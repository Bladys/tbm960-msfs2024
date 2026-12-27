# -*- coding: utf-8 -*-
"""Vues d'instruments du nouveau poste. cameras(texte, noeuds) rend cameras.cfg avec les vues 29 a 34 recalees sur le nouveau volume et trois vues de plus apres celle de la tablette.
La tablette garde sa place dans la liste : sa page appelle « la septieme vue d'instrument » (type 2, rang 6). Une vue ajoutee avant elle casserait son bouton. Dix vues d'instruments au plus ont un raccourci : on y est.
Place et point vise en pouces, repere H ; champ vertical = arctan(zoom x 3,3125), soit 44,8 degres a 0.30. L'oeil du pilote (eyepoint) ne change pas."""
import re, uuid
import numpy as np
OEIL = np.array([12.6, 22.3, -142.5]); ESPACE = uuid.UUID("5d6f1f0e-7c1b-4a52-9b0a-9c6a2f6b9601"); G = "TBM960_VOLANT_G_MASQUE"; RESUME = ""
champ = lambda z=.30: float(np.tan(np.arctan(z * 3.3125) / 2))
# numero, nom interne, titre, noeuds qui doivent etre a l'image, place, point vise, variable qui masque le volant, ce qu'on y fait
VUES = [
    (29, "INSTRUMENT_ECRAN_PILOTE", "Écran du pilote", ["GAU_009_VERRE", "GAU_010_01", "GAU_010_12"], (12.8, 14.2, -124.9), (12.8, 13.2, -113.0), G, "Écran de pilotage et ses douze touches : le volant s'efface tant que la vue est choisie"),
    (30, "INSTRUMENT_ECRAN_CENTRAL", "Écran central", ["CEN_029_VERRE", "CEN_030_01", "CEN_030_12"], (0., 14.2, -124.9), (0., 13.2, -113.0), None, "Moteur, carburant, carte et listes de contrôle"),
    (31, "INSTRUMENT_PYLONE", "Pylône : gaz, volets, compensateurs, carburant", [n for n in ("CON_001", "CON_005", "CON_006", "CON_007", "CON_008", "CON_009", "CON_010")], (1.6, 15.5, -134.5), (0., .8, -119.8), None, "Manette des gaz, levier de volets, molette de profondeur, ailerons, GND FEATHER, sélecteur"),
    (32, "INSTRUMENT_TRAIN", "Train, dégivrage et frein de parc", ["GAU_018", "GAU_024", "GAU_029", "GAU_031", "GAU_032", "GAU_033"], (13.6, 9.7, -127.9), (13.6, 6.1, -114.9), G, "Levier et voyants du train, dégivrage, frein de parc : le volant du pilote s'efface tant que la vue est choisie"),
    (33, "INSTRUMENT_PLAFOND_MOTEUR", "Plafond : électricité et moteur", ["SUP_009", "SUP_011", "SUP_012", "SUP_013", "SUP_014", "SUP_016", "SUP_017", "SUP_018", "SUP_019", "SUP_020", "SUP_021"], (-2.9, 23.8, -142.0), (-2.9, 31.2, -132.2), None, "Barre jaune, SOURCE, GENERATOR, IGNITION, ENGINE MODE, AUX BP, FUEL SEL, STARTER, AP/TRIMS"),
    (34, "INSTRUMENT_PLAFOND_FEUX", "Plafond : éclairage", ["SUP_001", "SUP_002", "SUP_003", "SUP_004", "SUP_005", "SUP_006", "SUP_007", "SUP_008"], (6.9, 23.6, -142.6), (6.9, 30.8, -132.8), None, "TEST, phares, navigation, éclats, éclairage intérieur"),
    (36, "INSTRUMENT_ECRANS_TACTILES", "Écrans tactiles", ["CEN_032_VERRE", "CEN_033", "CEN_035", "CEN_036_VERRE", "CEN_037", "CEN_039"], (-3.1, 11.6, -125.2), (-3.1, 6.7, -114.6), None, "Les deux écrans tactiles et leurs boutons : radios, plan de vol, réglages"),
    (37, "INSTRUMENT_PILOTE_AUTOMATIQUE", "Pilote automatique", ["CEN_002", "CEN_008", "CEN_016", "CEN_022", "CEN_026", "CEN_028"], (.2, 19.7, -123.4), (.2, 18.9, -113.9), None, "Bandeau du pilote automatique : modes, cap, altitude, vitesse"),
    (38, "INSTRUMENT_DISJONCTEURS", "Disjoncteurs", ["DIS_*"], (-10.0, -4.0, -119.5), (-22.6, -5.2, -119.5), None, "Tableau des disjoncteurs, à droite du copilote")]


def angles(o, v): d = np.array(v, float) - np.array(o, float); return np.degrees(np.arctan2(-d[0], d[2])), np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2])))      # cap (droite +), tangage (haut +)


def a_l_image(o, v, P, z=.30, L=16 / 9):
    """Position de chaque point dans l'image, entre -1 et 1 (au-dela : hors cadre)."""
    o, v, P = (np.array(x, float) for x in (o, v, P)); a = v - o; a /= np.linalg.norm(a); d = np.cross([0, 1., 0], a) * -1; d /= np.linalg.norm(d); h = np.cross(a, d) * (1 if np.cross(a, d)[1] > 0 else -1); q = P - o; p = q @ a; g = champ(z); return np.c_[(q @ d) / p / g / L, (q @ h) / p / g, p]


def points(noms, N):
    import fnmatch
    L = [n for f in noms for n in fnmatch.filter(N, f) if N[n]["triangles"] or "*" not in f]; return L, [[v / .0254 for v in N[n]["pivot_m"]] for n in L]


def bloc(num, nom, titre, o, v, var, d):
    x = (np.array(o, float) - OEIL) * (-1, 1, 1) * .0254; c, t = angles(o, v)
    return "\n".join(["[CAMERADEFINITION.%d]" % num, 'Title = "%s"' % nom, 'UITitle = "%s"' % titre, "GUID = {%s}" % str(uuid.uuid5(ESPACE, nom)).upper(), 'Description = "%s"' % d, 'Origin = "Virtual Cockpit"', 'Category = "Cockpit"', 'SubCategory = "Instrument"', 'SubCategoryItem = "None"', "InitialZoom = 0.30",
                      "InitialXyz = %.3f, %.3f, %.3f" % tuple(x + 0.), "InitialPbh = %.1f, 0.0, %.1f" % (t, c + 0.)] + (['VarToggle_EX1 = "%s"' % var] if var else [])) + "\n\n"


def cameras(t, N, supprime=()):
    """Remplace les blocs 29 a 34, garde la tablette au caractere pres, ajoute 36 a 38. La vue de la tablette ne change que de place, du meme decalage que la tablette."""
    global RESUME
    for num, nom, titre, noms, o, v, var, d in VUES:
        b = bloc(num, nom, titre, o, v, var, d); m = re.search(r"(?ms)^\[CAMERADEFINITION\.%d\]\n.*?(?=^\[|^;|\Z)" % num, t)
        if num <= 34: assert m and 'Title = "%s"' % nom in m.group(0), nom; t = t.replace(m.group(0), b)
        else: assert not m, num; t = t.rstrip("\n") + "\n\n" + ("; ---------- Vues du nouveau poste, apres la tablette pour ne pas changer son rang ----------\n" if num == 36 else "") + b
    import tablette; m = re.search(r"(?ms)(^\[CAMERADEFINITION\.35\]\nTitle = \"INSTRUMENT_TABLETTE\".*?^InitialXyz = )([^\n]+)", t); x = np.array([float(v) for v in m.group(2).split(",")]) + tablette.DECALE * (-1, 1, 1) * .0254; t = t.replace(m.group(0), m.group(1) + "%.3f, %.3f, %.3f" % tuple(x))      # la vue rapprochee suit la tablette
    t = t.rstrip("\n") + "\n"; nums = [int(x) for x in re.findall(r"(?m)^\[CAMERADEFINITION\.(\d+)\]", t)]; assert nums == list(range(len(nums))), nums; inst = re.findall(r'(?ms)^\[CAMERADEFINITION\.(\d+)\](?:(?!^\[).)*?SubCategory = "Instrument"', t); assert len(inst) <= 10 and inst.index("35") == 6, inst
    RESUME = "%d vues d'instruments (six recalees, trois ajoutees), tablette toujours septieme" % len(inst); return t


if __name__ == "__main__":
    import json, os, sys
    N = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../travail/jeu/noeuds.json", encoding="utf-8"))
    for num, nom, titre, noms, o, v, var, d in VUES:
        L, P = points(noms, N); X = a_l_image(o, v, P); hors = [n for n, x in zip(L, X) if abs(x[0]) > .97 or abs(x[1]) > .97]; print("%d %-30s cap %6.1f tangage %6.1f ; x %.2f a %.2f, y %.2f a %.2f, distance %.1f po ; %s" % (num, nom, *angles(o, v), X[:, 0].min(), X[:, 0].max(), X[:, 1].min(), X[:, 1].max(), X[:, 2].min(), "HORS CADRE " + str(hors) if hors else "tout dans le cadre"), [n for n in noms if "*" not in n and n not in N] or "")
