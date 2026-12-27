# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''            (FOND, dict(part3=.08, part4=.03, petit3=8.0, surface3=30.0)),        # garnitures vues par les glaces et par les portes ouvertes : trop allegees, on voyait le ciel a travers l'avion
''', '''            (("QUEUE_OUIES",), dict(PEAU, part4=.015)),
            (FOND, dict(part3=.08, part4=.05, petit3=8.0, surface3=30.0)),        # garnitures vues par les glaces et par les portes ouvertes : trop allegees, on voyait le ciel a travers l'avion
            (("CABINE_ARMOIRES", "PC_HABILLAGE_"), dict(petit3=8.0, surface3=30.0)),
            (("VITRE_HUBLOT_F", "VITRE_HUBLOT_R", "VITRE_DROITE", "VITRE_PILOTE"), dict(part4=.05)),      # au dernier niveau, il ne restait d'un hublot qu'un triangle
'''),
('''            (("PC_", "PP_CAISSON", "ISSUE_REBORD", "VITRE_HUBLOT_CADRE_"), dict(petit3=5.0, surface3=25.0)))      # portes ouvertes, au troisieme niveau : la porte de cabine relevee etait en lambeaux
''', '''            (("PC_", "PP_CAISSON", "ISSUE_REBORD"), dict(petit3=5.0, surface3=25.0)))      # portes ouvertes, au troisieme niveau : la porte de cabine relevee etait en lambeaux
BOUCHONS = dict(EQ_TRAPPE_ELT=24, EQ_GRILLE=60, GPU_TRAPPE_PEAU=24, ISSUE_CACHE=16, CARB_PORTE=12, PC_CUVETTE=24, PP_POIGNEE_BOITE=16, VITRE_PB_COUVRE_JOINT=24)      # petites pieces qui ferment un trou de la tole -> triangles gardes aux niveaux 3 et 4 : trop petites pour les reglages communs, elles laissaient voir le ciel
for n in BOUCHONS:
    for q in (3, 4): SRC[n]["petit%d" % q] = SRC[n]["surface%d" % q] = 0.0
'''),
('''    NV.ANGLE = 42 if q < 4 else 80 ''', '''    if nom in BOUCHONS and q > 2: SRC[nom]["part%d" % q] = min(1.0, BOUCHONS[nom] / max(1, int(E.VIS[nom].sum())))
    NV.ANGLE = 42 if q < 4 else 80 '''),
('''NIV_CAB = dict(NIV, petit=(0, .7, 2.6, 12, 30), surface=(0, .35, 5, 60, 700), mini=(1, .20, .040, .010, .003))      # amenagement de la cabine : a 70 m on le voit encore par les portes ouvertes ; au dernier niveau, portes fermees, seulement ce qui assombrit les vitres
''', '''NIV_CAB = dict(NIV, petit=(0, .7, 2.6, 22, 30), surface=(0, .35, 5, 200, 700), mini=(1, .20, .040, .010, .005))      # amenagement de la cabine : a 100 m, seulement ce qui assombrit les vitres ; les parois ont leurs reglages (FOND) : portes ouvertes, elles cachent le ciel
'''),
])
