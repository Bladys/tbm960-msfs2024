# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''            (("QUEUE_OUIES",), dict(PEAU, part4=.015)),
''', '''            (("QUEUE_OUIES",), dict(PEAU, part4=.015)),
            (("KARMAN_CARENAGE_AV", "KARMAN_CARENAGE_AR"), dict(PEAU, part3=.12, part4=.08)),      # son bord du haut se redressait : une fente sur le ciel au-dessus de l'emplanture
            (("VITRE_PB_CADRE_INT", "VITRE_DROITE_CADRE_INT", "VITRE_PILOTE_CADRE_INT"), dict(part3=.05, part4=.03)),      # encadrements clairs du poste : trop alleges, une pointe barrait la glace
            (("EQ_GRILLE_FOND", "EQ_GRILLE_CAISSON"), {}), (("EQ_GRILLE",), dict(niv=4)),      # ouies du condenseur : au dernier niveau, le fond suffit a fermer le trou
'''),
('''BOUCHONS = dict(EQ_TRAPPE_ELT=24, EQ_GRILLE=60, GPU_TRAPPE_PEAU=24, ISSUE_CACHE=16, CARB_PORTE=12, PC_CUVETTE=24, PP_POIGNEE_BOITE=16, VITRE_PB_COUVRE_JOINT=24)''', '''BOUCHONS = dict(EQ_TRAPPE_ELT=24, EQ_GRILLE_FOND=16, GPU_TRAPPE_PEAU=24, ISSUE_CACHE=24, CARB_PORTE=12, PC_CUVETTE=24, PP_POIGNEE_BOITE=16, PP_LEVIER_EXT=16, VITRE_PB_COUVRE_JOINT=24)'''),
('''m.piece, m.recale = SRC[nom], nom.startswith(RECALE)
''', '''m.piece, m.recale = SRC[nom], nom.startswith(RECALE) or nom in BOUCHONS
'''),
])
