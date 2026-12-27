# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("niveaux.py", [
('''def simplifie(o, part, angle=42, coutures=False):
''', '''ANGLE = 42                                                                       # aretes plus vives que cela (degres) : gardees nettes apres allegement ; une arete nette double ses sommets


def simplifie(o, part, angle=None, coutures=False):
    angle = angle or ANGLE
'''),
])
remplace("exporter_fus.py", [
('''    for m in E.MASQUE.values(): m.piece, m.recale = SRC[nom], nom.startswith(RECALE)
''', '''    for m in E.MASQUE.values(): m.piece, m.recale = SRC[nom], nom.startswith(RECALE)
    NV.ANGLE = 42 if q < 4 else 80                                                # dernier niveau, moins de 50 pixels de haut : presque tout est lisse, un tiers de sommets en moins
'''),
('''            (("SOUTE_PORTE_PEAU",), dict(PEAU, part3=.16, part4=.10)),            # traversee par une bande oblique
            (("PEAU_AV_",), dict(PEAU, part3=.10, part4=.06)),                    # flancs du nez : les bandes de peinture obliques se cassaient en zigzag
            (FOND, dict(part3=.08, part4=.05)),                                   # garnitures vues par les glaces : trop allegees, on voyait le ciel a travers l'avion
''', '''            (("SOUTE_PORTE_PEAU",), dict(PEAU, part3=.16)),                       # traversee par une bande oblique
            (("PEAU_AV_",), dict(PEAU, part3=.10)),                               # flancs du nez : les bandes de peinture obliques se cassaient en zigzag
            (("QUEUE_JOINTS", "QUEUE_CHARNIERES", "QUEUE_GUIGNOL_", "QUEUE_DETECTEUR_GIVRE", "QUEUE_ANTENNES_NAV", "KARMAN_FERRURE_"), dict(PEAU, niv=4)),      # petites pieces posees sur la tole : moins d'un pixel au dernier niveau
            (FOND, dict(part3=.08, part4=.03, petit3=8.0, surface3=30.0)),        # garnitures vues par les glaces et par les portes ouvertes : trop allegees, on voyait le ciel a travers l'avion
            (("PC_", "PP_CAISSON"), dict(petit3=5.0, surface3=25.0)),             # porte de cabine : relevee, elle etait en lambeaux
'''),
('''NIV_CAB = dict(NIV, petit=(0, .7, 2.6, 22, 30), surface=(0, .35, 5, 200, 700), mini=(1, .20, .040, .010, .010))      # amenagement de la cabine : a 100 m, seulement ce qui assombrit les vitres
''', '''NIV_CAB = dict(NIV, petit=(0, .7, 2.6, 12, 30), surface=(0, .35, 5, 60, 700), mini=(1, .20, .040, .010, .003))      # amenagement de la cabine : a 70 m on le voit encore par les portes ouvertes ; au dernier niveau, portes fermees, seulement ce qui assombrit les vitres
'''),
])
