# -*- coding: utf-8 -*-
# famille.py : planche P des logements, matieres du train et des logements (lignes du train seulement)
R = [
(''' ("X", "MECANISME_AILE", 4096))      # planches de texture''',
 ''' ("X", "MECANISME_AILE", 4096), ("P", "PUITS_PRINCIPAL", 4096))      # planches de texture'''),
('''MINI = dict(W=.13, Y=.09, J=.06, X=.06)''', '''MINI = dict(W=.13, Y=.09, J=.06, X=.06, P=.06)'''),
('''    "verin_gris": ((.330, .312, .280), .36, .15, .04, .06, ((.55, .53, .50), .35), .18, "vérin de train, corps gris chaud"),
    "verin_bronze": ((.430, .255, .100), .32, 1, .06, .07, ((.62, .42, .20), .35), .15, "vérin de train, tube protégé couleur bronze"),
    "frein_gris": ((.300, .300, .295), .46, .25, .08, .08, ((.55, .55, .54), .35), .35, "étrier de frein, fonderie peinte en gris clair"),
    "disque_acier": ((.345, .335, .320), .30, 1, .10, .10, ((.60, .58, .56), .3), .28, "disque de frein en acier"),
    "garniture_frein": ((.070, .062, .055), .78, 0, .15, .08, ((.14, .12, .10), .2), .30, "garniture de frein"),
''',
'''    # train principal : une matiere par metal ou peinture, sans nuage ; la salete vient de patine_aile.py, seulement dans les creux et pres d'un axe graisse ou du frein
    "train_laque": ((.765, .762, .742), .31, 0, .006, .020, ((.46, .45, .42), .16), .035, "train principal, fonderies et portes, peinture blanche satinée"),      # [M] photo Daher b
    "porte_tissee": ((.755, .752, .730), .34, 0, .006, .020, ((.55, .54, .50), .06), .030, "porte basse, tissage très fin sous la peinture blanche"),      # le tissage est un relief seul : patine_aile.RELIEF_J
    "puits_blanc": ((.715, .715, .690), .38, 0, .010, .025, ((.55, .54, .50), .10), .045, "logement du train, structure peinte en blanc"),
    "jante_grise": ((.300, .286, .262), .44, 0, .012, .025, ((.52, .50, .47), .20), .060, "jante principale, peinture gris brun satinée"),      # [M] photo Daher b : .4 fois la clarte de la porte
    "jante_levre": ((.560, .550, .525), .34, 1, .020, .035, ((.70, .69, .67), .20), .060, "lèvre de la jante principale, aluminium usiné"),
    "moyeu_clair": ((.560, .550, .520), .40, 0, .010, .025, ((.62, .61, .58), .15), .050, "bride et bouchon d'essieu, peinture gris clair"),
    "pneu": ((.0170, .0168, .0166), .72, 0, .05, .04, ((.036, .035, .033), .15), .050, "caoutchouc"),
    "pneu_use": ((.0300, .0292, .0280), .74, 0, .06, .04, ((.050, .048, .044), .15), .040, "bande de roulement"),
    "verin_gris": ((.440, .420, .390), .40, 1, .015, .035, ((.60, .58, .55), .22), .060, "vérin de train, corps en acier gris satiné"),      # [P] video d'un TBM 940 : metal gris satine, reflets nets
    "verin_bronze": ((.430, .255, .100), .32, 1, .020, .040, ((.62, .42, .20), .22), .050, "vérin de train, tube protégé couleur bronze"),
    "frein_gris": ((.430, .428, .415), .44, 0, .010, .025, ((.56, .55, .53), .16), .070, "étrier de frein, fonderie peinte en gris clair uni"),      # [M] photo Daher d
    "disque_acier": ((.345, .335, .320), .30, 1, .04, .05, ((.60, .58, .56), .20), .100, "disque de frein en acier"),
    "garniture_frein": ((.070, .062, .055), .78, 0, .06, .05, ((.14, .12, .10), .12), .120, "garniture de frein"),
'''),
('''"frein_gris": ("grain", .10, .0022), ''', '''"frein_gris": ("grain", .055, .0010), "train_laque": ("grain", .45, .0005), "porte_tissee": ("grain", .45, .0004), "puits_blanc": ("grain", .35, .0006), "jante_grise": ("grain", .10, .0007), "moyeu_clair": ("grain", .12, .0006), "pneu": ("grain", .05, .0012), "pneu_use": ("grain", .08, .0030), '''),
('''"verin_gris": .03, "verin_bronze": .025, "frein_gris": .035, ''', '''"train_laque": .040, "porte_tissee": .03, "puits_blanc": .03, "jante_grise": .040, "jante_levre": .035, "moyeu_clair": .03, "verin_gris": .03, "verin_bronze": .025, "frein_gris": .045, '''),
]
