# -*- coding: utf-8 -*-
"""Table unique des planches de texture du fuselage : construire, cuire, peindre, finaliser, exporter et empaqueter la lisent tous. Une planche de plus = une ligne ici.

Champs : nom (debut du nom des cartes cuites), mat (matiere et images du jeu), cote (pixels de la couleur), comp et norm (pixels de COMP et de NORM), patine (fonction de patine_fus), mini (largeur mini d'un ilot, en pouces, pour trois pixels),
         bavard (nom pour les journaux). ppi vise : voir CONTRAT_REFONTE.md.
Une planche sans piece est ignoree partout. A, F, B, Q, D portent de la peinture exterieure : elles existent en autant d'exemplaires que de livrees ; P, S, C et les autres n'existent qu'une fois."""

JEUX = dict(
    A=dict(nom="fuselage_av", mat="TBM960_FUSELAGE_AV", cote=4096, comp=2048, norm=2048, patine="peau", mini=.13),
    B=dict(nom="fuselage_ar", mat="TBM960_FUSELAGE_AR", cote=4096, comp=2048, norm=2048, patine="peau", mini=.14),
    F=dict(nom="fuselage_mi", mat="TBM960_FUSELAGE_MI", cote=4096, comp=2048, norm=2048, patine="peau", mini=.12),                # refonte : peau de la partie cabine, prise a B : la peinture autour des portes est deux fois plus fine
    Q=dict(nom="empennage", mat="TBM960_EMPENNAGE", cote=4096, comp=2048, norm=2048, patine="empennage", mini=.20),
    D=dict(nom="ouvrants", mat="TBM960_OUVRANTS", cote=4096, comp=2048, norm=2048, patine="ouvrants", mini=.17),
    C=dict(nom="parois", mat="TBM960_CABINE_PAROIS", cote=4096, comp=2048, norm=2048, patine="cabine", mini=.10),                 # refonte : garnitures hautes, plafond, arche, cadres de hublot
    G=dict(nom="meubles", mat="TBM960_CABINE_MEUBLES", cote=4096, comp=2048, norm=2048, patine="cabine", mini=.07),               # refonte : paroi basse, table, meubles, ecran, prises, soute
    K=dict(nom="cabine", mat="TBM960_CABINE", cote=4096, comp=2048, norm=2048, patine="cabine", mini=.12, fige="uv_poste_simple.npz"),      # poste de pilotage simple, provisoire : UV et images de la 0.7.0 gardees telles quelles (module TBM960_POSTE compris), jusqu'au poste detaille
    # ---- refonte : interieurs des portes, escaliers, cadres, coffre ; vus de tres pres, jamais repeints par une livree
    P=dict(nom="portes_int", mat="TBM960_PORTES_INT", cote=4096, comp=4096, norm=4096, patine="ouvrants", mini=.07),
    T=dict(nom="escalier_coffre", mat="TBM960_ESCALIER_COFFRE", cote=4096, comp=4096, norm=4096, patine="ouvrants", mini=.10),
    # ---- refonte : sieges ; un seul siege deplie, les autres sont ses jumeaux
    S=dict(nom="sieges", mat="TBM960_SIEGES", cote=4096, comp=2048, norm=4096, patine="cabine", mini=.05),
)
LETTRES = "".join(l for l, j in JEUX.items() if not j.get("fige"))      # une planche figee n'est ni rangee, ni cuite, ni repeinte
MODULES_CABINE = ("cabine", "sieges", "cabine_parois", "cabine_meubles")      # tout ce qui va dans le modele TBM960_CABINE, avec les pieces marquees dedans=1

# matieres sans carte cuite : V vitrages, L lumieres, E etiquettes, I et J immatriculation, R bandes opaques, U bandes transparentes (coutures, rivets), H relief des toles peintes (joints, mastic, vis et rivets noyes : prend la couleur de la peinture dessous), N le meme avec sa couleur (joint noir), M moquette et X carbone, raccordables (UV en pouces, ombre dans la couleur des sommets)
SANS_CARTE = "VLEIJRUMXHN"
PERCE = "VEIJUHN"                      # ne cachent pas ce qui est derriere (vitres, films, coutures)
ENTIERES = "VLEIJUHN"                  # gardees entieres : aucune face retiree
FILMS = "EUHN"                         # decalcomanies : jamais allegees, un peu decollees au loin

# grain fin : nom -> (image, force de la normale). Le carreau et l'echelle viennent de details.json et de la finesse reelle de la planche (ppi_<lettre>).
DETAILS = dict(CUIR=("TBM960_DETAIL_CUIR_NORM.png", 1.0), CUIR_PERFORE=("TBM960_DETAIL_CUIR_PERFORE_NORM.png", 1.0), GARNITURE=("TBM960_DETAIL_GARNITURE_NORM.png", 0.45), MOQUETTE=("TBM960_DETAIL_MOQUETTE_NORM.png", 1.0), CIEL=("TBM960_DETAIL_CIEL_NORM.png", .8), PEINTURE=("TBM960_DETAIL_PEINTURE_NORM.png", .8), COMPOSITE=("TBM960_DETAIL_COMPOSITE_NORM.png", 1.0), PANNEAU=("TBM960_DETAIL_PANNEAU_NORM.png", .5))
RACCORD = dict(M="MOQUETTE", X="CARBONE")                       # matieres repetees : TBM960_<nom>_{ALBD,COMP,NORM}, cote du carreau dans matieres.json
BANDES = ("TBM960_BANDES_ALBD.png", "TBM960_BANDES_COMP.png", "TBM960_BANDES_NORM.png")
TOLE = ("TBM960_TOLE_ALBD.png", "TBM960_TOLE_COMP.png", "TBM960_TOLE_NORM.png")


def matiere_de(lettre, detail=""):
    """nom de la matiere d'une piece : celle de sa planche, ou sa variante avec un grain fin (memes images, un carreau de detail en plus)."""
    return JEUX[lettre]["mat"] + ("_" + detail if detail else "")
