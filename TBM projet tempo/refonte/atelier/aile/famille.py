# -*- coding: utf-8 -*-
"""Famille « ailes » du TBM 960 : ailes, volets et leur mecanisme, ailerons, spoilers, winglets, train principal. Noms, planches de texture, commandes et budgets lus par les outils communs."""
import numpy as np
NOM, TITRE, RACINE, COLLECTION = "aile", "Ailes et train principal du TBM 960", "AILE", "AILES"
MODULES = "peau saumon volet mecavolet gauchissement jambe roue_princ puits equipement".split()
ATLAS = (("W", "AILE", 4096), ("Y", "VOILURE", 4096), ("J", "TRAIN_PRINCIPAL", 4096), ("X", "MECANISME_AILE", 4096), ("P", "PUITS_PRINCIPAL", 4096))      # planches de texture, communes aux deux ailes ; "E" etiquettes, "V" transparents et "L" lumineux n'en ont pas
MINI = dict(W=.13, Y=.09, J=.06, X=.06, P=.06)                                           # largeur minimale d'un ilot, en pouces : trois pixels
MOITIE_NORM = "WYXP"                                                                  # relief a la moitie de la couleur ; celui des trains (J) garde la pleine definition : lettres du pneu, fonderies (lu par peindre.py)
BUDGET = dict(peau=37500, saumon=19000, volet=15500, mecavolet=67000, gauchissement=36000, jambe=40000, roue_princ=27000, puits=30500, equipement=16800)
COTES = ("g", "d")                                                                # tout est decrit a la place de l'aile GAUCHE ; une piece d'un seul cote porte cote="g" ou cote="d"
CLES = dict(volet=0.0, aileron=0.0, tab=0.0, train=0.0, amorti=0.0, roue=0.0)     # repos : volets rentres, gouvernes au neutre, train SORTI, amortisseur DETENDU
ANIMS = dict(volet=("VOLET", 340), aileron=("AILERON", 100), tab=("COMPENSATEUR_AILERON", 60), train=("TRAIN_PRINCIPAL", 200), amorti=("AMORTISSEUR_PRINCIPAL", 50), roue=("ROUE_PRINCIPALE", 60))
PAS_GOUV = dict(aileron=2)                                                       # deux images entre deux cles : les bielles et tambours tournent, une interpolation plus lache les decale
GOUV, LIMITES = ("aileron", "tab"), dict(aileron=(-20.0, 15.0), tab=(-14.0, 14.0))      # degres ; les autres commandes vont de 0 a 1 (volet : 1 = 34 deg, 0,294 = decollage ; train : 1 = rentre ; amorti : 0,8 = avion pose ; roue : 1 = un tour)
OPPOSES = {"aileron": lambda v: -v * (15 / 20 if v < 0 else 20 / 15), "tab": lambda v: 0.0}      # aile droite : aileron contraire ; pas de compensateur
CACHES = {}
_V = (.02, .1, .2, .294, .45, .6, .8, 1.0)
JEUX = dict(volet=[("volet %.2f" % v, dict(volet=v)) for v in _V],
            aileron=[("aileron %+d" % v, dict(aileron=v)) for v in (-20, -14, -7, 5, 10, 15)] + [("aileron %+d tab %+d" % (a, t), dict(aileron=a, tab=t)) for a, t in ((-20, -14), (15, 14), (0, 14), (0, -14))],
            train=[("train %.2f" % v, dict(train=v)) for v in (.15, .2, .28, .36, .45, .55, .65, .75, .82, .88, 1.0)],
            amorti=[("amorti %.2f" % v, dict(amorti=v)) for v in (.2, .4, .6, .8, 1.0)], roue=[("roue %.3f" % (i / 30), dict(roue=i / 30, amorti=.8)) for i in range(1, 11)], ensemble=[("volet 1 aileron 15", dict(volet=1.0, aileron=15.0)), ("volet 1 aileron -20", dict(volet=1.0, aileron=-20.0))])
VUES = dict(DESSUS=((138, 0, -160), (0, 1, .001), 236), DESSOUS=((138, 0, -160), (0, -1, .001), 236), AV=((138, -8, -140), (0, 0, 1), 236), AR=((138, -8, -190), (0, 0, -1), 236), COTE=((235, 8, -160), (1, 0, 0), 90),
            PHOTO=((138, -4, -155), (.35, .42, 1), 225), PHOTO_AR=((130, -8, -170), (.45, .38, -1), 220), PHOTO_BAS=((120, -12, -165), (.5, -.45, -1), 210), PHOTO_AVB=((120, -14, -155), (.55, -.32, 1), 215),
            BOUT=((242, 11, -158), (1, .25, .75), 74), FEUX=((238, 3.6, -138), (.35, .1, 1), 17), VOLET=((114, -16, -188), (.35, -.35, -1), 185), VOLET_HAUT=((114, -14, -186), (.2, .75, -1), 185),
            RAIL_I=((34, -24, -182), (.8, -.45, -1), 26), RAIL_C=((113, -15, -178), (.7, -.6, -1), 26), RAIL_E=((199, -7, -172), (-.8, -.5, -1), 24), AILERON=((220, 0, -170), (.3, .6, -1), 60), AILERON_BAS=((220, -1, -170), (.3, -.7, -1), 60),
            TRAIN=((70, -33, -158), (.75, .05, .85), 50), TRAIN_INT=((70, -33, -158), (-.9, .05, .7), 50), TRAIN_AR=((68, -33, -160), (.35, .0, -1), 50), TRAIN_AV=((68, -33, -158), (0, 0, 1), 50), PUITS=((58, -18, -156), (.05, -1, .15), 62), PUITS_AR=((56, -19, -156), (.35, -.8, -.7), 58))
PEINTES, LISSES, PEAU_LISSE = ("fuselage_ext", "vis_peinte"), ("fuselage_ext",), True      # finitions repeintes selon la livree
VUES_FINES = ("PORTE_JAMBE_CAISSON", "PORTE_BASSE_CAISSON", "PUITS_POCHE", "PUITS_TRANCHEE")      # pieces a grands triangles, presque caches par une autre : l'exporteur y cherche un jour tous les 4,5 mm avant d'effacer une face (exporter.points_fins)
FACES_GARDEES = ("PUITS_FAISCEAU_BOUT", "AILE_LONGERON_AR", "AILE_NERVURE_", "AILE_DOUBLURE_", "AILE_JOUE_SPOILER", "AILE_LEVRE_SPOILER", "COMMANDE_FOND", "SAUMON_JOINTS", "SAUMON_COMPARTIMENT", "SAUMON_CADRE", "AILE_BOUDIN_FOND")                                        # bout du fourreau noir qui entre dans la cloison du logement : efface jusqu'ici, il s'arretait dans le vide
DECORATION = "decoration_aile"                                                    # Sirocco et N132, peints d'apres la position
VARIANTES = ((".BLANC_NEUTRE", "blanc"), (".CONE_NOIR", None), (".NOIR_INTEGRAL", "satin"))
VARIANTES = tuple(v for v in VARIANTES if v[1])
FINITIONS = {                                                                     # nom : couleur lineaire, rugosite, metal, variations (couleur, rugosite), usure d'arete (couleur, force), crasse, libelle
    "nid_blanc": ((.70, .70, .675), .42, 0, .03, .05, ((.55, .54, .50), .15), .14, "composite nid d'abeilles, face blanche marquée par les alvéoles"),
    "aile_int_blanc": ((.72, .72, .70), .36, 0, .02, .05, ((.50, .50, .48), .25), .16, "structure d'aile peinte en blanc"),
    "primaire_jaune": ((.430, .470, .130), .46, 0, .06, .05, ((.52, .52, .46), .30), .16, "aluminium, primaire jaune-vert"),
    "rail_creme": ((.640, .620, .530), .33, 0, .03, .06, ((.50, .49, .45), .35), .22, "rail de volet peint en blanc crème"),
    "rail_nu": ((.115, .113, .110), .34, .65, .12, .10, ((.42, .41, .39), .45), .30, "piste du rail, métal gris foncé poli par les galets"),
    "graisse": ((.120, .066, .020), .26, 0, .25, .12, ((.20, .13, .05), .1), .20, "graisse brune"),
    "verin_volet_noir": ((.0170, .0170, .0175), .34, 0, .10, .07, ((.30, .29, .28), .45), .18, "vérin de volet, alliage anodisé noir"),
    "vis_noire": ((.040, .038, .036), .30, .75, .10, .08, ((.38, .36, .33), .5), .25, "vis du vérin, acier traité noir graissé"),
    "bielle_alu": ((.500, .505, .505), .36, .85, .05, .07, ((.70, .70, .70), .35), .20, "tube d'aluminium"),
    # train principal : une matiere par metal ou peinture, sans nuage ; la salete vient de patine_aile.py, seulement dans les creux et pres d'un axe graisse ou du frein
    "train_laque": ((.765, .762, .742), .31, 0, .006, .020, ((.46, .45, .42), .16), .035, "train principal, fonderies et portes, peinture blanche satinée"),      # [M] photo Daher b
    "porte_tissee": ((.755, .752, .730), .34, 0, .006, .020, ((.55, .54, .50), .06), .030, "porte basse, tissage très fin sous la peinture blanche"),      # le tissage est un relief seul : patine_aile.RELIEF_J
    "puits_blanc": ((.715, .715, .690), .38, 0, .010, .025, ((.55, .54, .50), .10), .045, "logement du train, structure peinte en blanc"),
    "jante_grise": ((.150, .141, .127), .42, 0, .012, .025, ((.42, .40, .37), .18), .060, "jante principale, peinture gris brun satinée"),      # [M] photo Daher b : .4 fois la clarte de la porte
    "jante_levre": ((.255, .242, .218), .33, 0, .012, .025, ((.52, .50, .47), .18), .050, "lèvre de la jante principale, même peinture, plus claire"),
    "moyeu_clair": ((.370, .362, .342), .40, 0, .010, .025, ((.62, .61, .58), .15), .050, "bride et bouchon d'essieu, peinture gris clair"),
    "cadmium_pale": ((.600, .520, .365), .36, 1, .04, .05, ((.70, .66, .55), .25), .120, "acier cadmié, passivation pâle"),      # [M] photo Daher b : blocs au bout des axes du compas
    "caoutchouc_gris": ((.118, .106, .097), .66, 0, .22, .06, ((.20, .185, .17), .3), .10, "caoutchouc vieilli, gris brun"),      # [M] photo Daher b : bouchon sous le compas bas
    "ecrou_sombre": ((.092, .083, .072), .44, .8, .02, .04, ((.34, .32, .28), .20), .100, "écrou autofreineur, acier à film sec sombre"),      # [M] photo Daher b : ecrou et rondelle brun sombre, bout du filet beige dore
    "chrome_dur": ((.655, .650, .636), .155, 1, .010, .030, ((.74, .74, .73), .10), .040, "chrome dur rectifié du tube coulissant"),      # [M] photo Daher b : reflets verticaux fondus, un peu ternes, fines rayures en travers
    "repere_rouge": ((.225, .041, .029), .56, 0, .020, .030, ((.36, .10, .08), .10), .060, "repère de glissement, peinture rouge brique"),      # [M] photo Daher b
    "repere_pneu": ((.062, .016, .013), .70, 0, .060, .040, ((.12, .04, .03), .15), .060, "repère de glissement sur le caoutchouc, rouge presque noir"),      # [M] photo Daher b agrandie
    "attache_sombre": ((.205, .202, .196), .48, .2, .02, .04, ((.36, .36, .35), .20), .100, "attache moulée de la porte basse, gris moyen"),      # [M] photo Daher b : .21 fois la clarte de la porte au meme endroit
    "pneu": ((.0170, .0168, .0166), .72, 0, .05, .04, ((.036, .035, .033), .15), .050, "caoutchouc"),
    "pneu_use": ((.0300, .0292, .0280), .74, 0, .06, .04, ((.050, .048, .044), .15), .040, "bande de roulement"),
    "verin_gris": ((.440, .420, .390), .40, 1, .015, .035, ((.60, .58, .55), .22), .060, "vérin de train, corps en acier gris satiné"),      # [P] video d'un TBM 940 : metal gris satine, reflets nets
    "verin_bronze": ((.430, .255, .100), .32, 1, .020, .040, ((.62, .42, .20), .22), .050, "vérin de train, tube protégé couleur bronze"),
    "frein_gris": ((.430, .428, .415), .44, 0, .010, .025, ((.56, .55, .53), .16), .070, "étrier de frein, fonderie peinte en gris clair uni"),      # [M] photo Daher d
    "disque_acier": ((.345, .335, .320), .30, 1, .04, .05, ((.60, .58, .56), .20), .100, "disque de frein en acier"),
    "garniture_frein": ((.070, .062, .055), .78, 0, .06, .05, ((.14, .12, .10), .12), .120, "garniture de frein"),
    "anodise_rouge": ((.330, .036, .062), .25, 1, .08, .08, ((.62, .46, .44), .35), .16, "aluminium anodisé rouge"),      # bouchon de carburant [M] vue officielle du 960, F-HAHF, DGA : rouge sombre, brillant comme un miroir teinte
    "pion_raye": ((.500, .040, .030), .42, 0, .05, .05, ((.40, .10, .08), .1), .10, "vernis rouge de contrôle de serrage"),
    "stratifie_vert": ((.430, .470, .345), .56, 0, .06, .06, ((.55, .57, .47), .12), .16, "stratifié verre et résine verdâtre, face intérieure d'un carénage"),
    "plastique_ciel": ((.340, .530, .800), .38, 0, .015, .03, ((.50, .65, .85), .10), .05, "plastique bleu ciel"),
    "degivreur": ((.0100, .0100, .0104), .20, 0, 0, 0, ((.03, .03, .03), 0), 0, "boudin de dégivrage en caoutchouc noir, uni et lustré"),      # remplace la finition commune (.42, avec nuages) pour l'aile [M] N961PG, N4MD, F-HAHF : noir uni, brillant comme un miroir ; rugosite [E] .15 a .25
    "radome_noir": ((.0105, .0105, .0112), .19, 0, 0, 0, ((.03, .03, .03), 0), 0, "radome peint en noir brillant, uni"),      # [M] F-HEGM, N960DH : un miroir ; le noir commun a des nuages qui cassaient le bord des reflets
    "vis_bronze": ((.215, .162, .112), .30, 1, .06, .06, ((.50, .42, .33), .30), .15, "vis du bout d'aile, acier un peu doré"),      # [M] brunes sur la peinture blanche (N960DH, F-HAHF), claires et dorees sur la peinture bleu nuit (photo Mussot)
    "meche_noire": ((.0140, .0140, .0145), .60, 0, .10, .05, ((.05, .05, .05), .2), .08, "mèche d'électricité statique"),
    "pcb_noir": ((.0100, .0105, .0110), .34, 0, .08, .05, ((.05, .05, .05), .1), .05, "circuit imprimé noir"),
    "led_jaune": ((.620, .520, .060), .34, 0, .05, .05, ((.6, .5, .1), 0), .04, "diode à éclats éteinte, phosphore jaune"),
    "lentille_phare": ((.340, .350, .360), .07, .35, .04, .03, ((.6, .6, .6), 0), .03, "lentille moulée du phare"),
    "lumiere_phare": ((.930, .950, 1.00), .25, 0, 0, .02, ((.9, .9, .9), 0), .02, "phare d'atterrissage allumé"),
    "lumiere_roulage": ((.930, .950, 1.00), .25, 0, 0, .02, ((.9, .9, .9), 0), .02, "phare de roulage allumé"),
    "lumiere_nav_rouge": ((.900, .030, .020), .25, 0, 0, .02, ((.9, .1, .1), 0), .02, "feu de position rouge (aile gauche)"),
    "lumiere_nav_verte": ((.020, .850, .260), .25, 0, 0, .02, ((.1, .9, .3), 0), .02, "feu de position vert (aile droite)"),
    "lumiere_eclat": ((.950, .960, 1.00), .25, 0, 0, .02, ((.9, .9, .9), 0), .02, "feu à éclats blanc"),
    "lumiere_reconnaissance": ((.950, .200, .120), .25, 0, 0, .02, ((.9, .2, .1), 0), .02, "feu de reconnaissance au sol"),
}
GRAIN = {"degivreur": ("grain", 1.2, .0006), "nid_blanc": ("maille", .25, .0016), "graisse": ("grain", .10, .0060), "rail_nu": ("grain", .06, .0006), "frein_gris": ("grain", .055, .0010), "train_laque": ("grain", .45, .0005), "porte_tissee": ("grain", .45, .0004), "puits_blanc": ("grain", .35, .0006), "jante_grise": ("grain", .10, .0007), "moyeu_clair": ("grain", .12, .0006), "pneu": ("grain", .05, .0012), "pneu_use": ("grain", .08, .0030), "garniture_frein": ("grain", .06, .0030), "aile_int_blanc": ("grain", .30, .0008), "meche_noire": ("tresse", .05, .0015), "stratifie_vert": ("toile", .05, .0012)}
ARRONDI = {"nid_blanc": .03, "aile_int_blanc": .03, "rail_creme": .035, "rail_nu": .02, "verin_volet_noir": .025, "vis_noire": .012, "bielle_alu": .02, "train_laque": .040, "porte_tissee": .03, "puits_blanc": .03, "jante_grise": .040, "jante_levre": .035, "moyeu_clair": .03, "verin_gris": .03, "verin_bronze": .025, "frein_gris": .045, "disque_acier": .02, "pcb_noir": .008, "led_jaune": .006, "lentille_phare": .01, "vis_bronze": .010, "meche_noire": .008, "stratifie_vert": .02, "plastique_ciel": .015}
GLACES = {"verre_feu": ("TBM960_GLACE_FEUX", (.93, .95, .97), .04)}           # glace du bout d'aile [M] essai dans le jeu du 25/12 : la couleur du verre teinte ce qu'on voit au travers, sombre elle eteint le feu ; claire a .14, elle blanchissait toute la baie
# lumieres : nom de la matiere, teinte, luminance en candelas par metre carre [D] page Exterior Lights : phare d'atterrissage 765 000 cd, roulage 90 000, eclats 400 au moins ; l'exporteur s'arrete a 200 000
LUMIERES = {"lumiere_phare": ("TBM960_AILE_PHARE", (.93, .95, 1.0), 200000.0), "lumiere_roulage": ("TBM960_AILE_ROULAGE", (.93, .95, 1.0), 120000.0), "lumiere_nav_rouge": ("TBM960_AILE_NAV_ROUGE", (1.0, .05, .03), 20000.0), "lumiere_nav_verte": ("TBM960_AILE_NAV_VERTE", (.03, 1.0, .30), 20000.0),
            "lumiere_eclat": ("TBM960_AILE_ECLAT", (.95, .96, 1.0), 150000.0), "lumiere_reconnaissance": ("TBM960_AILE_RECONNAISSANCE", (1.0, .10, .06), 16000.0)}

# ------------------------------------------------------------------ modeles exportes : aile et jambe de train a part, de chaque cote
_TRAIN = ("JAMBE_", "ROUEP_", "PORTE_"); _CACHE = ("MVOLET_MOTEUR", "MVOLET_FUSELAGE")      # ce qui est dans le fuselage (moteur des volets, premiere bielle) reste dans le fichier Blender et la visionneuse
_OS_TRAIN = ("JAMBE", "COULISSE", "ROUE", "COMPAS_H", "COMPAS_B", "VERIN_CORPS", "VERIN_TIGE", "PORTE_JAMBE", "BIELLE_PORTE", "FLEXIBLE_FREIN", "FLEXIBLE_VERIN")      # groupes du train : leurs etiquettes le suivent aussi
def est_train(nom, o=None): return nom.startswith(_TRAIN) or (o is not None and o.get("os") in _OS_TRAIN)
def est_aile(nom, o=None): return not est_train(nom, o) and not nom.startswith(_CACHE)
# seuils : pour cent de la hauteur d'ecran occupes par la sphere du modele. Aile : sphere de 6,2 m, niveau 0 a moins de 4,7 m de son milieu, niveau 1 jusqu'a 15 m ; train : sphere de 1,2 m, niveau 0 a moins de 3 m
_SA, _ST = (140, 45, 15, 4.5, 0), (45, 17, 6.5, 2.2, 0)
MODELES = {"TBM960_AILE_GAUCHE": dict(cote="g", pieces=est_aile, seuils=_SA), "TBM960_AILE_DROITE": dict(cote="d", pieces=est_aile, seuils=_SA), "TBM960_TRAIN_GAUCHE": dict(cote="g", pieces=est_train, seuils=_ST), "TBM960_TRAIN_DROIT": dict(cote="d", pieces=est_train, seuils=_ST)}
# niveaux eloignes : morceaux abandonnes (pouces, pouces carres), arete visee, part gardee au moins
NIV = dict(petit=(0, .5, 1.6, 5, 14), surface=(0, .2, 1.6, 12, 120), arete=(0, 2.0, 5.0, 11, 26), mini=(1, .42, .13, .036, .007))
_SANS = dict(petit1=0.0, surface1=0.0); _PEAU = dict(petit2=0.0, surface2=0.0, petit3=0.0, surface3=0.0, petit4=0.0, surface4=0.0)
REGLAGES = ((("TOLE_",), dict(_SANS, part1=1.0, niv=2)), (("ETIQUETTE_LOGO_WINGLET",), dict(loin=4)), (("ETIQUETTE_EQ_JET", "ETIQUETTE_MV_JACKING", "ETIQUETTE_EQ_PLACARD"), dict(loin=2)),
            (("AILE_VIS_BOUDIN",), dict(_SANS, part1=.20, niv=2)),                                                   # points des vis, encore visibles a dix metres
            (("AILE_EXTRADOS", "AILE_INTRADOS"), dict(_PEAU, part1=1.0, part2=.5, part3=.16, part4=.045)), (("SAUMON_BORD_FUITE", "SAUMON_WINGLET", "SAUMON_SOMMET"), dict(_PEAU, part1=1.0, part2=.30, part3=.12, part4=.035)), (("SAUMON_BORD",), dict(_PEAU, part1=1.0, part2=.35, part3=.20, part4=.12)), (("AILE_BOUDIN_FOND",), dict(niv=2)), (("SAUMON_JOINTS",), dict(_SANS, part1=1.0, niv=2)),
            (("SAUMON_COMPARTIMENT",), dict(_PEAU, niv=5, part1=.70, part2=.50, part3=.30, part4=.12)), (("SAUMON_CADRE",), dict(_PEAU, part1=1.0, part2=.30, part3=.12, part4=.04)), (("SAUMON_PHARE_BOITIER", "SAUMON_PHARE_LENTILLES"), dict(_PEAU, niv=5, part2=.22, part3=.08, part4=.03)), (("SPOILER_PLAQUE",), dict(_PEAU, part1=1.0, part2=.50, part3=.25, part4=.12)),   # derriere la glace des feux il reste toujours un fond
             (("AILE_BOUDIN",), dict(_PEAU, part1=1.0, part2=.28, part3=.09, part4=.03)),
            (("VOLET_CORPS",), dict(_PEAU, part1=1.0, part2=.25, part3=.08, part4=.02)), (("AILERON_CORPS",), dict(_PEAU, part1=1.0, part2=.40, part3=.16, part4=.05)), (("EQ_RADOME_POINTS", "EQ_RADOME_VIS"), dict(niv=2)), (("EQ_RADOME",), dict(_PEAU, part1=.50, part2=.24, part3=.10, part4=.03)), (("EQ_RADAR_COLLIER", "EQ_RADAR_CORPS"), dict(part1=.70, part2=.3, part3=.10)), (("TAB_CORPS",), dict(_PEAU, part1=1.0, part2=.40, part3=.16, part4=.05)),
            (("PUITS_POCHE_VIS",), {}), (("PUITS_POCHE", "PUITS_TRANCHEE", "AILE_BORD_TRAIN"), dict(_PEAU, part2=.40, part3=.18, part4=.08)),   # le puits reste ferme a tous les niveaux : sans lui, on verrait le ciel a travers l'aile
            (("AILE_LOGEMENT", "AILE_LONGERON_AR"), dict(petit3=0.0, surface3=0.0, part3=.08)), (("MVOLET_CARENAGE",), dict(_PEAU, part1=.50, part2=.24, part3=.09, part4=.03)), (("MVOLET_", "COMMANDE_", "SPOILER_BOULONS", "SPOILER_APPUI", "SPOILER_FERRURE"), dict(garde=.32)), (("AILE_CLOISON_PIED",), {}), (("AILE_CLOISON",), dict(part2=.2, part3=.06, petit3=0.0, surface3=0.0)), (("AILE_MARCHE",), dict(_PEAU, niv=5, part2=.30, part3=.12, part4=.04)), (("EQ_BOUCHON_ANNEAU", "EQ_BOUCHON"), dict(petit3=0.0, surface3=0.0)),
            (("JAMBE_VERIN_FAISCEAU", "JAMBE_VERIN_FLEXIBLES", "JAMBE_FLEXIBLE_VERIN", "JAMBE_VERIN_LIGATURES"), dict(niv=3)), (("JAMBE_VERIN_CORPS", "JAMBE_VERIN_TUBE", "JAMBE_VERIN_TIGE", "JAMBE_VERIN_BAGUES"), dict(_PEAU, niv=5, part2=.25, part3=.10, part4=.04)),
            (("PORTE_JAMBE_CAISSON",), dict(_PEAU, niv=5, part2=.28, part3=.05, part4=.018)), (("PORTE_JAMBE_PANNEAU", "PORTE_BASSE_PANNEAU", "PORTE_BASSE_CAISSON"), dict(_PEAU, part2=.28, part3=.12, part4=.05)), (("ROUEP_PNEU", "ROUEP_JANTE"), dict(_PEAU, part1=.5, part2=.22, part3=.09, part4=.035)), (("JAMBE_FUT", "JAMBE_FOURCHE", "JAMBE_CHROME"), dict(part1=.45, part2=.16, part3=.06, part4=.03, petit3=0.0, surface3=0.0, petit4=0.0, surface4=0.0)))
def _tube(c, axe, r, l0, l1, n3=9, n4=6):
    """tube vu de loin : quelques faces, de l0 a l1 le long de l'axe depuis c (pouces, repere H, cote gauche) ; reduit comme les autres pieces, un tube si etroit perdait des faces et laissait un vide dans la jambe."""
    def f(q):
        if q < 3: return None
        u = np.asarray(axe, float); u = u / np.linalg.norm(u); v = np.cross(u, (0, 0, 1.0) if abs(u[2]) < .9 else (1.0, 0, 0)); v /= np.linalg.norm(v); w = np.cross(u, v); n = n3 if q == 3 else n4; k = 1 / np.cos(np.pi / n) ** .5; t = 2 * np.pi * np.arange(n + 1) / n; C = np.asarray(c, float); P = lambda a, l: tuple(C + r * k * (np.cos(a) * v + np.sin(a) * w) + l * u)
        return [([P(t[i], l0), P(t[i + 1], l0), P(t[i + 1], l1), P(t[i], l1)], tuple(np.mean([P(t[i], l0), P(t[i + 1], l1)], 0))) for i in range(n)]
    return f


_VERIN = (58.68, -20.53, -164.80), (.9975, -.0701, 0.0)                           # axe du verin de train, repere H, cote gauche
LOINTAINS = {"JAMBE_CHROME": _tube((76.27, 0, -161.08), (0, 1, 0), 1.35, -38.75, -20.5), "JAMBE_VERIN_TUBE": _tube(*_VERIN, .87, -2.8, 2.8)}
# encre des etiquettes selon la livree : dessous noir et winglet noir dans « Noir integral » ; pas de logo sur l'avion blanc
BLANCHIR, EFFACER = ("logo_winglet_tbm", "eq_jet_avant", "eq_placard_carburant"), {"blanc": ("logo_winglet_tbm", "logo_winglet_960")}
NOEUDS_GARDES = ("COULISSE",)      # les cales de roue s'accrochent a ce noeud : il existe a tous les niveaux
TOUJOURS = ("volet", "aileron", "train")
FICHIER = "TBM960_AILES.blend"
CAMERA = ((9.0, -13.5, 3.2), (1.6, 3.6, -.4), 35, (2.2, 4.0, -.4), 6.0)          # vue d'ouverture du fichier Blender : l'aile gauche, de trois quarts avant


def _dehors(P):
    """points de vue qui sont vraiment dehors : ni dans le fuselage, ni dans l'epaisseur de l'aile a 1,5 pouce pres (le puits du train, ouvert, reste). Enfermes, ils montraient des faces que personne ne voit"""
    import cotes_aile as G
    x, y, a = P.T; X = np.clip(x, 29.7, 240.0); d = (x > 28) & (x < 241) & (a < G.a_ba(X)) & (a > G.a_bf(X))
    if d.any(): i = np.nonzero(d)[0]; d[i] = (y[i] < G.y_haut(X[i], a[i]) + 1.5) & (y[i] > G.y_bas(X[i], a[i]) - 1.5)
    return P[~((x < 28) & (y > -32) & (y < 60)) & ~(d & ~((x > 30.7) & (x < 79.1) & (a > -166.5) & (a < -146.2)))]


def POINTS_DE_VUE():
    """points d'ou l'aile gauche peut etre vue (pouces, repere H), pour retirer les faces jamais vues : de loin tout autour, de pres sous le volet ouvert, dans le puits, autour de la jambe et du bout d'aile."""
    def boule(n, r, c): i = np.arange(n) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - 2 * i / n; q = np.sqrt(1 - z * z); return np.stack([c[0] + r[0] * q * np.cos(ph), c[1] + r[1] * z, c[2] + r[2] * q * np.sin(ph)], 1)
    def grille(x, y, a): X, Y, A = np.meshgrid(x, y, a, indexing="ij"); return np.stack([X.ravel(), Y.ravel(), A.ravel()], 1)
    loin = np.vstack([boule(150, (250, 190, 200), (125, -5, -160)), boule(140, (150, 55, 80), (125, -6, -160))]); bout = boule(60, (26, 20, 28), (238, 9, -152)); train = np.vstack([boule(70, (34, 26, 30), (72, -36, -158)), boule(50, (18, 20, 19), (72, -38, -158))])
    puits = grille(np.linspace(30, 84, 7), (-46, -34, -27), np.linspace(-172, -142, 5)); volets = np.vstack([grille(np.linspace(32, 206, 14), (-44, -30, -16, 2), (-196, -212, -238)), grille(np.linspace(32, 206, 14), (-46, -30), (-172, -184))]); dessus = grille(np.linspace(140, 236, 9), (4, 14, 30), (-150, -176, -196, -216)); ailerons = grille(np.linspace(198, 244, 6), (-26, -14, -6, 6), (-158, -176, -194))
    loin, bout, train, puits, volets, dessus, ailerons = map(_dehors, (loin, bout, train, puits, volets, dessus, ailerons))
    return [({}, np.vstack([loin, bout, train, puits, volets, dessus])), (dict(volet=1.0, aileron=15.0), np.vstack([loin, volets, dessus, ailerons])), (dict(volet=1.0, aileron=-20.0, tab=14.0), np.vstack([volets, ailerons, dessus])), (dict(volet=.294, aileron=7.0), np.vstack([volets, dessus, ailerons])),
            (dict(train=.35), np.vstack([train, puits])), (dict(train=.6), np.vstack([train, puits])), (dict(train=1.0), np.vstack([loin, puits])), (dict(amorti=.8), np.vstack([train, puits])), (dict(amorti=1.0, roue=.3), train)]


_GV = {"peau": "AILE", "saumon": "AILE", "volet": "VOLETS", "mecavolet": "VOLETS", "gauchissement": "AILERONS", "jambe": "TRAIN_PRINCIPAL", "roue_princ": "TRAIN_PRINCIPAL", "puits": "TRAIN_PRINCIPAL", "equipement": "AILE_EQUIPEMENTS"}
def GROUPE_VISIONNEUR(n, o):
    """groupe de la liste des pieces, dans le visionneur."""
    return _GV.get(str(o.get("module", "")), "AILE_EQUIPEMENTS")


PEAUX_VISIONNEUR = ("AILE_EXTRADOS", "AILE_INTRADOS", "AILE_BOUDIN", "AILE_BA_", "AILE_VIS", "TOLE_", "AILE_BORD_TRAIN", "AILE_JOINT_KARMAN", "AILE_CLOISON", "AILE_MARCHE", "AILE_TALON", "MVOLET_CARENAGE", "EQ_BOUCHON", "EQ_EMBASE", "EQ_MISE", "EQ_PURGE", "EQ_AMARRAGE", "ETIQUETTE_EQ", "ETIQUETTE_AILE"); GROUPES_PEAUX = ("SPOILER",)      # ce que le visionneur retire pour montrer l'interieur
