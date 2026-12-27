# -*- coding: utf-8 -*-
"""Decoupe du fuselage en quatre modeles : qui porte quoi. Table unique, lue par l'exporteur, ses controles, les etapes apres export et le paquet. Sans Blender, sans numpy.

Pourquoi quatre : le jeu mesure chaque module a part et refuse son niveau le plus detaille des qu'il est trop petit a l'ecran pour son nombre de sommets. D'un bloc, le fuselage n'affichait jamais son niveau 0 ;
coupe en quatre, chaque morceau a quatre fois moins de sommets et reste mesure a la taille du fuselage entier (MESURE_COMMUNE). Regle : une piece mobile suit la commande qui l'anime ; une piece fixe suit son module de construction. Jamais de liste de noms de pieces."""

MODELES = ("TBM960_FUSELAGE", "TBM960_EMPENNAGE", "TBM960_PORTES", "TBM960_CABINE")
DOSSIER = dict(TBM960_FUSELAGE="TBM960_Fuselage", TBM960_EMPENNAGE="TBM960_Empennage", TBM960_PORTES="TBM960_Portes", TBM960_CABINE="TBM960_Cabine")      # dossier de chaque module sous attachments/Rays
GUID = dict(TBM960_FUSELAGE="{c0f60c18-7dbc-41fd-9317-c0c6dc112d4f}", TBM960_EMPENNAGE="{f4777aaf-8d97-4a95-b8a7-9d800cb09573}", TBM960_PORTES="{b000601a-090d-47ea-9b24-b96c00458926}", TBM960_CABINE="{d59c6b14-d8ef-467a-9937-5285ddf54193}")
FIXES = {m: m[7:] + "_MESH" for m in MODELES}                                    # maillage des pieces fixes ; FUSELAGE_MESH et CABINE_MESH gardent leur nom d'avant la coupe
MESURE_COMMUNE = True                                                            # True : le jeu mesure les quatre modules sur la boite du fuselage entier, comme avant la coupe (plein_format.py) ; False : chacun sur la sienne, qui ne contient pas ses portes ouvertes. A 13 m, les portes gardent ainsi leur niveau 0 a tous les reglages

PAR_COMMANDE = dict(direction="TBM960_EMPENNAGE", profondeur="TBM960_EMPENNAGE", tab_dir="TBM960_EMPENNAGE", tab_prof="TBM960_EMPENNAGE", oxygene="TBM960_FUSELAGE",
                    cabine="TBM960_PORTES", pilote="TBM960_PORTES", soute="TBM960_PORTES", gpu="TBM960_PORTES", issue="TBM960_PORTES")
PAR_MODULE = dict(empennage="TBM960_EMPENNAGE", porte_cabine="TBM960_PORTES", escalier="TBM960_PORTES", porte_pilote="TBM960_PORTES", coffre="TBM960_PORTES", issue="TBM960_PORTES")      # le reste : TBM960_FUSELAGE


def modele_de(nom, module, atlas, commande=None, dedans=False, cabine=("cabine",)):
    """modele qui porte une piece. module : o["module"] ; commande : cle de l'animation de son noeud (articulation_fus), None si elle est fixe ; dedans : o["dedans"] ; cabine : jeux_fus.MODULES_CABINE."""
    if commande: return PAR_COMMANDE[commande]
    if atlas == "V" and nom.startswith("VITRE_"): return "TBM960_FUSELAGE"         # une vitre vers le dehors reste avec le fuselage, meme construite avec la cabine
    if dedans or module in cabine or nom == "CABINE_PLAFONNIERS": return "TBM960_CABINE"
    if atlas == "J": return "TBM960_EMPENNAGE"                                   # immatriculation de la derive
    return PAR_MODULE.get(module) or ("TBM960_PORTES" if nom.startswith("ISSUE_") else "TBM960_FUSELAGE")      # cadre fixe de l'issue de secours : range avec le vitrage dans les anciens fichiers


# plancher que le jeu impose a chaque niveau d'apres son nombre de sommets (SDK, page LOD Selection System) : hauteur a l'ecran, en %. Le jeu prend le plus grand des deux, plancher ou minSize ecrit : on ecrit
# le plancher du reglage Ultra, et chaque reglage applique le sien.
COURBE = ((0, 0, 0, 0), (2500, .7, 1, 1.4), (5000, 1.4, 2, 2.8), (30000, 8.5, 12, 17), (60000, 17, 24, 33.9), (150000, 42.4, 60, 84.9), (250000, 70.7, 100, 141.4), (500000, 100, 141.4, 199.9), (1000000, 141.2, 199.7, 282.5))
REGLAGES_JEU = dict(ultra=1, haut=2, moyen=3)


def plancher(sommets, reglage="ultra"):
    k = REGLAGES_JEU[reglage]
    for a, b in zip(COURBE, COURBE[1:]):
        if sommets <= b[0]: return a[k] + (b[k] - a[k]) * (sommets - a[0]) / (b[0] - a[0])
    return COURBE[-1][k] * sommets / COURBE[-1][0]


# niveaux de detail voulus : part des triangles du niveau 0, plafond de sommets
PART = (1.0, .48, .18, .05, .01)
PLAFOND = (250000, 140000, 75000, 30000, 500)
PLAFOND_PROPRE = {("TBM960_PORTES", 1): 98000}                                    # sous 106 800 sommets, ce niveau reste affiche a 13 m au reglage Medium, celui du proprietaire (2560 x 1440)


_JEUX = []


def jeux():
    """table des planches du fuselage (src/fuselage/jeux_fus.py), chargee par son chemin : src/fuselage a des modules de meme nom que ceux de src."""
    if not _JEUX:
        import importlib.util, os
        s = importlib.util.spec_from_file_location("jeux_fus_table", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuselage", "jeux_fus.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _JEUX.append(m)
    return _JEUX[0]


PEAUX, PEINTES = "AFB", "AFBQD"                                                   # planches de la peau du fuselage ; planches peintes par les livrees


def matieres(lettres):
    """noms des matieres de ces planches, variantes a grain fin comprises"""
    J = jeux(); return tuple(J.JEUX[l]["mat"] + d for l in lettres if l in J.JEUX for d in [""] + ["_" + x for x in J.DETAILS])
