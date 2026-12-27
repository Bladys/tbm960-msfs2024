# -*- coding: utf-8 -*-
"""Marquages du groupe de parc Raystudio « GPU TBM SERIES » : tailles des dessins et pose sur les pièces des autres modules. Aucune géométrie propre : pieces() rend [].

TAILLES : image -> (largeur, hauteur en mm, points par pouce) ; dessins_gpu_marquages.py dessine exactement à ces tailles, la pose les reprend : une seule table pour les deux.
Cotes en millimètres VRAIS (hauteurs déjà réduites, G.hauteur) : s vers l'arrière, y au-dessus du sol, lat vers la gauche du chariot. Conversion en pouces du repère commun dans _pose.
[M] mesuré sur les planches ; [E] estimé (texte ou place qu'aucune planche ne montre lisiblement)."""
import numpy as np
import cotes_gpu as G
import mouv_gpu_pupitre as MP                                                      # plan des commandes, partagé par le module pupitre

R = lambda h: float(G.hauteur(h))                                                 # hauteur lue sur la planche B -> hauteur vraie, mm

# ================================================================== tailles des dessins
LOGO_MM = 839.0 / 3043.1                                                          # mm par pixel de la planche « 06_Logo_Raystudio » : le mot (3 043 px) fait 839 mm de long
LOGO_CADRE = (128.0, 605.0, 3675.0, 1571.0)                                       # cadre du logo dans cette planche ; le dessin occupe x 140 à 3662, y 617 à 1559
LOGO_R = (619.5, 1442.5)                                                          # pied gauche du R, point de repère de la pose
TAILLES = {"gpu_logo": ((LOGO_CADRE[2] - LOGO_CADRE[0]) * LOGO_MM, (LOGO_CADRE[3] - LOGO_CADRE[1]) * LOGO_MM, 60), "gpu_serie": (620.0, 53.0, 60), "gpu_puissance": (370.0, 216.0, 60),
           "gpu_bande_rouge_g": (438.0, 52.0, 40), "gpu_bande_grise_g": (435.0, 43.0, 40), "gpu_bande_grise_d": (427.0, 42.0, 40), "gpu_bande_rouge_d": (404.0, 46.0, 40),
           **{"gpu_ecran_" + n: (*G.ECRAN["lumiere"], 127) for n in ("attente", "branche", "service")},      # 1200 x 760 pixels
           "gpu_txt_urgence": (86.0, 11.0, 300), "gpu_txt_marche": (44.0, 11.0, 300), "gpu_txt_arret": (36.0, 12.0, 300), "gpu_txt_tension": (44.0, 16.0, 300), "gpu_txt_mise": (54.0, 7.0, 300), "gpu_txt_coupure": (54.0, 7.0, 300),
           "gpu_txt_lampes": (58.0, 9.0, 300), "gpu_txt_defaut": (38.0, 11.0, 300), "gpu_txt_secteur": (42.0, 9.0, 300), "gpu_txt_sortie": (36.0, 9.0, 300),
           "gpu_txt_voyants": (30.0, 7.0, 300), "gpu_txt_acquitter": (34.0, 7.0, 300), "gpu_txt_400v": (26.0, 7.0, 300), "gpu_txt_28v": (26.0, 7.0, 300),
           **{"gpu_picto_" + n: (l, l, 300) for n, l in dict(lampe=16.0, defaut=10.0, secteur=15.0, sortie=15.0, marche=11.0, arret=13.0).items()},
           "gpu_selecteur": (62.0, 40.0, 300), "gpu_crochet": (8.0, 31.0, 300), "gpu_arret_haut": (54.0, 15.0, 300), "gpu_arret_bas": (50.0, 15.0, 300),
           "gpu_triangle": (150.0, 131.0, 185), "gpu_arrivee": (112.0, 45.0, 300), "gpu_txt_distance": (94.0, 10.0, 300), "gpu_txt_sectionneur": (116.0, 12.0, 300), "gpu_txt_o": (8.0, 8.0, 300), "gpu_txt_i": (8.0, 8.0, 300),
           "gpu_charge": (114.5, 26.0, 300), "gpu_sortie": (56.0, 16.0, 300), "gpu_plaque": (126.0, 82.0, 300), "gpu_danger": (124.0, 36.0, 300), "gpu_levage": (98.0, 17.0, 300), "gpu_pneus": (54.0, 18.0, 300), "gpu_arrimage": (112.0, 17.0, 300),
           "gpu_contacteur": (31.0, 24.0, 130), "gpu_filtre": (48.0, 25.0, 130)}
SEL = 16.0, 50.0                                                                  # axe du sélecteur dans l'image gpu_selecteur, mm depuis le coin haut gauche (il tombe sous l'image)
ARC = 41.0, 27.0                                                                  # du centre de la collerette au bord extérieur de gpu_arret_haut, et au bord intérieur de gpu_arret_bas, mm


# ================================================================== pose
DECORS = []
FLANC = {1: ((1, 0, 0), (0, 0, -1)), -1: ((-1, 0, 0), (0, 0, 1))}                  # normale et sens de lecture : l'arrière est à droite de l'observateur du flanc gauche, l'avant à droite de celui du flanc droit
ARRIERE = (0, 0, -1), (-1, 0, 0)


def _pose(nom, sur, o, n, x, libelle, ref="", image=None, k=1.0, **q):
    """nom : étiquette ; image : dessin (le nom par défaut) ; o : centre, mm (lat, y, a) ; k : agrandissement"""
    l, h, _ = TAILLES[image or nom]; f = lambda v: tuple(float(w) for w in v)
    DECORS.append(dict(nom=nom, sur=sur, o=f(np.asarray(o, float) / G.IN), n=f(n), x=f(x), l=l * k / G.IN, h=h * k / G.IN, forme="rect", libelle=libelle, ref=ref, **({"image": image} if image else {}), **q))


def flanc(nom, sur, cote, s, y, libelle, ref="", lat=G.DEMI, **q): _pose(nom, sur, (cote * lat, y, -s), *FLANC[cote], libelle, ref, **q)
def arriere(nom, sur, lat, y, libelle, ref="", s=G.LONGUEUR, **q): _pose(nom, sur, (lat, y, -s), *ARRIERE, libelle, ref, **q)
def pupitre(nom, sur, lat, v, libelle, ref="", retourne=False, **q): _pose(nom, sur, MP.BAS + lat * MP.U + v * MP.V, MP.N, -MP.U if retourne else MP.U, libelle, ref, **q)      # v : distance au bord bas du pupitre, le long de la pente


# ------------------------------------------------------------------ flancs (planche B : faits B11, B12, B31 ; planche C : 28 VDC / 400 A sur les deux côtés)
_cx, _cy = ((LOGO_CADRE[0] + LOGO_CADRE[2]) / 2 - LOGO_R[0]) * LOGO_MM, (LOGO_R[1] - (LOGO_CADRE[1] + LOGO_CADRE[3]) / 2) * LOGO_MM      # du pied du R au centre du dessin
Y_LOGO, Y_SERIE = 1046.0, 901.5                                                   # ligne de base du mot ; milieu de « GPU TBM SERIES »
for c, let, mot, s0, s1, pan in ((1, "g", "gauche", 452.0, 827.5, "CAISSE_PORTE_G"), (-1, "d", "droit", 1168.0, 816.0, "CAISSE_PANNEAU_D")):
    flanc("gpu_logo_" + let, pan, c, s0 + c * _cx, Y_LOGO + _cy, "Logo Raystudio du flanc %s" % mot, "[M] planche B, en-tête et flanc ; mot de 839 mm" + ("" if c > 0 else " ; place à 40 mm près, la vue droite de la planche ne s'accorde pas mieux avec elle-même [E]"), image="gpu_logo")
    flanc("gpu_serie_" + let, pan, c, s1, Y_SERIE, "« GPU TBM SERIES », flanc %s" % mot, "[M] planche B" + ("" if c > 0 else " ; place à 40 mm près, la vue droite de la planche ne s'accorde pas mieux avec elle-même [E]"), image="gpu_serie")
    flanc("gpu_puissance_" + let, "CAISSE_QUART_" + let.upper(), c, 1791.0 if c > 0 else 1779.0, 818.0, "« 28 VDC / 400 A » et barre oblique rouge, quart arrière %s" % mot, "[M] planches A et C ; lignes resserrées avec la hauteur du chariot" + ("" if c > 0 else " ; place à 20 mm près [E]"), image="gpu_puissance")
flanc("gpu_bande_rouge_g", "CAISSE_FLANC_G", 1, 305.0, 702.0, "Bande rouge oblique du flanc gauche", "[M] planche B, fait B12")
flanc("gpu_bande_grise_g", "CAISSE_FLANC_G", 1, 738.5, 706.0, "Bande grise oblique du flanc gauche", "[M] planche B, fait B12")
flanc("gpu_bande_grise_d", "CAISSE_FLANC_D", -1, 795.0, 702.0, "Bande grise oblique du flanc droit", "[M] planche B, fait B31")
flanc("gpu_bande_rouge_d", "CAISSE_BANDE", -1, 366.0, 639.5, "Bande rouge du flanc droit, sur la bande noire, juste sous la coque blanche", "[M] planche B, fait B31 ; hauteur ramenée de 53 à 46 mm, comme celle de la bande noire")

# ------------------------------------------------------------------ pupitre (légendes des planches A, B et C illisibles : textes de la fiche)
_v = lambda q: MP.montee(q["h"])
_a, _m, _b, _s = G.ARRET, G.MARCHE, G.ARRET_BP, G.SELECTEUR
pupitre("gpu_txt_urgence", "PUPITRE_PANNEAU", _a["lat"], _v(_a) + 60.0, "« ARRÊT D'URGENCE », au-dessus du coup de poing", "[E] place")
pupitre("gpu_arret_haut", "PUPITRE_ARRET_COLLERETTE", _a["lat"], _v(_a) + ARC[0] - TAILLES["gpu_arret_haut"][1] / 2, "« ARRÊT D'URGENCE » en arc, haut de la collerette jaune", "[E]", plat="haut")
pupitre("gpu_arret_bas", "PUPITRE_ARRET_COLLERETTE", _a["lat"], _v(_a) - ARC[1] - TAILLES["gpu_arret_bas"][1] / 2, "« TOURNER POUR RÉARMER » en arc, bas de la collerette jaune", "[E]", plat="haut")
pupitre("gpu_txt_marche", "PUPITRE_PANNEAU", _m["lat"], _v(_m) + 27.0, "« MARCHE », au-dessus du bouton vert", "[M] place, planche B")
pupitre("gpu_txt_mise", "PUPITRE_PANNEAU", _m["lat"], _v(_m) - 26.5, "« MISE SOUS TENSION », sous le bouton vert", "[M] place, planche B ; [E] texte")
pupitre("gpu_txt_arret", "PUPITRE_PANNEAU", _b["lat"], _v(_b) + 28.0, "« ARRÊT », au-dessus du bouton noir", "[M] place, planche B")
pupitre("gpu_txt_coupure", "PUPITRE_PANNEAU", _b["lat"], _v(_b) - 26.5, "« COUPURE DE SORTIE », sous le bouton noir", "[M] place, planche B ; [E] texte")
pupitre("gpu_picto_marche", "PUPITRE_MARCHE_LENTILLE", _m["lat"], _v(_m), "Symbole I (marche) sur le bouton vert", "CEI 60417-5007 ; planche A")
pupitre("gpu_picto_arret", "PUPITRE_ARRET_BP", _b["lat"], _v(_b), "Symbole O (arrêt) sur le bouton noir", "CEI 60417-5008 ; [E]")
pupitre("gpu_selecteur", "PUPITRE_PANNEAU", _s["lat"] + TAILLES["gpu_selecteur"][0] / 2 - SEL[0], _v(_s) + SEL[1] - TAILLES["gpu_selecteur"][1] / 2, "Graduation du sélecteur : 0 droit au repos, 28 V à 60 degrés à droite", "Mouvement du module pupitre")
pupitre("gpu_txt_tension", "PUPITRE_PANNEAU", _s["lat"], _v(_s) - 41.5, "« TENSION DE SORTIE », sous le sélecteur", "[M] place, planche B ; [E] texte")
for (lat, h), nom, haut, bas, dy in zip(G.TOUCHES, ("lampes", "defaut", "secteur", "sortie"), ("TEST LAMPES", "DÉFAUT", "SECTEUR", "SORTIE"), ("voyants", "acquitter", "400v", "28v"), (0.0, .6, 0.0, 0.0)):
    v = MP.montee(h); c = 1 if lat < 0 else -1
    pupitre("gpu_txt_" + nom, "PUPITRE_PANNEAU", lat, v + 21.0 + dy, "« %s », au-dessus de sa touche" % haut, "[M] place, planches B et C")
    pupitre("gpu_txt_" + bas, "PUPITRE_PANNEAU", lat, v - 20.0, "Légende sous la touche %s" % haut, "[M] place, planches B et C ; [E] texte")
    pupitre("gpu_crochet_" + nom, "PUPITRE_PANNEAU", lat + c * 23.0, v, "Filet clair à côté de la touche %s" % haut, "[M] planches A, B et C", image="gpu_crochet", retourne=c < 0)
    pupitre("gpu_picto_" + dict(lampes="lampe").get(nom, nom), "PUPITRE_TOUCHES", lat, v, "Pictogramme de la touche %s" % haut, "[E]")
for nom, t in (("attente", "secteur présent, sortie coupée, 0.0 V"), ("branche", "avion branché, 28.0 V, 0 A, prête"), ("service", "avion alimenté, 28.0 V, 42 A, barre de charge")):
    pupitre("gpu_ecran_" + nom, "PUPITRE_ECRAN", G.ECRAN["lat"], _v(G.ECRAN), "Page d'écran « %s » : %s" % (nom, t), "[M] style de la planche B ; [E] page", os="ECRAN_" + nom.upper())

# ------------------------------------------------------------------ sortie du câble : capot incliné, de l'arête avant (y 768, 87 mm devant la caisse) à la façade (y 845,5)
_ar, _ht = np.array([R(808.7), 87.0]), np.array([R(G.SORTIE_CABLE["boite"][2]), 4.7]); _pt = (_ht - _ar) / np.linalg.norm(_ht - _ar)      # (y, a) de l'arête avant et du haut ; pente
_cap = lambda t: ((0, *(_ar + t * _pt)), (0, -_pt[1], _pt[0]), (1, 0, 0))      # t : distance à l'arête avant, le long de la pente
_pose("gpu_sortie", "SORTIE_CAPOT", *_cap(96.7), "Légende de la sortie : 28 V continu, 400 A", "[M] place, planche A ; [E] texte")
_pose("gpu_charge_av", "SORTIE_CAPOT", *_cap(42.0), "« NE PAS DÉBRANCHER EN CHARGE », sur le capot de la sortie du câble", "[E]", image="gpu_charge", k=.80)

# ------------------------------------------------------------------ face arrière
arriere("gpu_triangle", "PUPITRE_ARRIERE", 0.0, sum(R(h) for h in G.TRIANGLE["h"]) / 2, "Triangle jaune à éclair, danger électrique, 150 mm", "[M] planches B et C, fait B28")
arriere("gpu_arrivee", "PUPITRE_ARRIERE", 212.0, 694.0, "Arrivée secteur : 400 V ~ 3P+N+T 50/60 Hz 63 A", "[E] place ; valeurs de la planche C")
arriere("gpu_charge_ar", "PUPITRE_ARRIERE", 212.5, 641.0, "« NE PAS DÉBRANCHER EN CHARGE », à côté de la prise secteur", "[E]", image="gpu_charge")
arriere("gpu_txt_distance", "PUPITRE_ARRIERE", -188.0, 663.0, "« COMMANDE À DISTANCE », à côté de la prise ronde", "[E]")
_y = R(G.SECTIONNEUR["h"]); _l = G.SECTIONNEUR["lat"]
arriere("gpu_txt_sectionneur", "PUPITRE_ARRIERE", _l, _y + G.SECTIONNEUR["cote"] / 2 + 12.0, "« SECTIONNEUR GÉNÉRAL », au-dessus de sa platine", "[E] place")
arriere("gpu_txt_i", "PUPITRE_SECTIONNEUR_PLATINE", _l, _y + 31.0, "I : sectionneur fermé, manette droite ; c'est le repos (sectionneur = 0), secteur présent", "Mouvement du module pupitre ; comportements_gpu.py : la commande à 1 coupe la sortie")
arriere("gpu_txt_o", "PUPITRE_SECTIONNEUR_PLATINE", _l - 31.0, _y, "O : sectionneur ouvert, manette tournée d'un quart de tour (sectionneur = 1)", "Mouvement du module pupitre ; comportements_gpu.py : la commande à 1 coupe la sortie")

# ------------------------------------------------------------------ levage, sur la face verticale des quatre coins noirs du toit
for c, let, mot in ((1, "G", "gauche"), (-1, "D", "droit")):
    flanc("gpu_levage_av" + let.lower(), "CAISSE_COIN_AV" + let, c, 552.0, R(G.COIN_AV["h"][0]) + 11.5, "Consigne de levage du coin avant %s" % mot, "[E] ; masse de la fiche", image="gpu_levage")
    flanc("gpu_levage_ar" + let.lower(), "CAISSE_COIN_AR" + let, c, 1912.0, R(G.COIN_AR["h"][0]) + 12.0, "Consigne de levage du coin arrière %s" % mot, "[E] ; masse de la fiche", image="gpu_levage")

# ------------------------------------------------------------------ dedans, porte ouverte
flanc("gpu_plaque", "INT_PLAQUE", 1, 173.0, 1043.0, "Plaque signalétique : numéro de série et année laissés vides", "[E] ; valeurs des planches B et C et de la fiche", lat=294.0)
flanc("gpu_danger", "INT_CAPOT_AV", 1, 176.0, 940.0, "« DANGER 400 V : couper le sectionneur général avant toute intervention »", "[E]", lat=292.0)
flanc("gpu_contacteur", "INT_CONTACTEUR", 1, 373.0, 1154.0, "Repère du contacteur de sortie : K1, 28 VDC, 400 A", "[E] ; courant des planches", lat=139.0)
flanc("gpu_filtre", "INT_FILTRE_RESISTANCE", 1, 1071.0, 806.0, "Repère du filtre de l'arrivée secteur : Z1, 3 x 400 V, 63 A", "[E] ; valeurs de la planche C", lat=-3.2)

# ------------------------------------------------------------------ jupes du châssis : arrimage au-dessus de chaque boucle, pression à côté de chaque roue (hauteurs de planche, sous 600 mm)
for c, let, mot in ((1, "G", "gauche"), (-1, "D", "droite")):
    for i, s in enumerate(G.OREILLES["s"]): flanc("gpu_arrimage_%d%s" % (i + 1, let.lower()), "CHASSIS_JUPE_" + let, c, s, 329.0, "« POINT D'ARRIMAGE », au-dessus de la boucle %s de la jupe %s" % (("avant", "arrière")[i], mot), "[E]", lat=G.LONGERON["lat"], image="gpu_arrimage")
    for x, s, y in (("av", 446.0, 372.0), ("ar", 1262.0, 440.0)): flanc("gpu_pneus_%s%s" % (x, let.lower()), "CHASSIS_JUPE_" + let, c, s, y, "Pression des pneus %s, jupe %s" % (dict(av="avant", ar="arrière")[x], mot), "[E] pression", lat=G.LONGERON["lat"], image="gpu_pneus")


def pieces(): return []
