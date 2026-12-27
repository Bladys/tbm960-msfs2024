# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''"VITRE_PILOTE_CADRE_INT"), dict(part3=.05, part4=.03)), ''', '''"VITRE_PILOTE_CADRE_INT"), dict(part3=.05, part4=.05)), '''),
('''            (FOND, dict(part3=.08, part4=.05, petit3=8.0, surface3=30.0)), ''', '''            (("CABINE_PAROIS_POSTE",), dict(part3=.14, part4=.05, petit3=8.0, surface3=30.0)), (("CABINE_PYLONE",), dict(part3=.06, petit3=8.0, surface3=30.0)),
            (FOND, dict(part3=.08, part4=.05, petit3=8.0, surface3=30.0)), '''),
('''            (("PC_", "PP_CAISSON", "ISSUE_REBORD"), dict(petit3=5.0, surface3=25.0)))''', '''            (("PC_SEUIL", "PC_CONTREMARCHE", "PC_HABILLAGE_"), dict(petit3=0.0, surface3=0.0, part3=.10)),      # seuil et montants de la porte
            (("PC_", "PP_CAISSON", "ISSUE_REBORD"), dict(petit3=5.0, surface3=25.0, part3=.016)))'''),
('''            (("CABINE_ARMOIRES", "PC_HABILLAGE_"), dict(petit3=8.0, surface3=30.0)),
''', '''            (("CABINE_ARMOIRES",), dict(petit3=8.0, surface3=30.0)),
'''),
('''            (("ISSUE_CADRE",), dict(part2=.20, niv=3)), ''', '''            (("ISSUE_CADRE",), dict(part2=.20, part3=.16, petit3=0.0, surface3=0.0, niv=4)), '''),
('''PP_LEVIER_EXT=16, VITRE_PB_COUVRE_JOINT=24)''', '''PP_LEVIER_EXT=16, VITRE_PB_COUVRE_JOINT=200)'''),
('''mini=(1, .20, .040, .010, .005))      # amenagement''', '''mini=(1, .20, .040, .010, .010))      # amenagement'''),
])
