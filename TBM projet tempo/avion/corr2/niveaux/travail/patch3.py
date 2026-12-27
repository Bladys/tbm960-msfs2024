# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''            (("QUEUE_JOINTS", "QUEUE_CHARNIERES", "QUEUE_GUIGNOL_", "QUEUE_DETECTEUR_GIVRE", "QUEUE_ANTENNES_NAV", "KARMAN_FERRURE_"), dict(PEAU, niv=4)),      # petites pieces posees sur la tole : moins d'un pixel au dernier niveau
''', '''            (("QUEUE_JOINTS", "QUEUE_CHARNIERES", "QUEUE_GUIGNOL_", "QUEUE_DETECTEUR_GIVRE", "QUEUE_ANTENNES_NAV"), dict(PEAU, niv=4, petit1=0.0, petit2=0.0, petit3=0.0, surface1=0.0, surface2=0.0, surface3=0.0)),      # petites pieces posees sur la tole : moins d'un pixel au dernier niveau
            (("KARMAN_FERRURE_",), dict(PEAU, niv=4)),
'''),
('''            (("PC_", "PP_CAISSON"), dict(petit3=5.0, surface3=25.0)),             # porte de cabine : relevee, elle etait en lambeaux
''', ''),
('''            (("PEAU_", "PC_TOLE", "PP_PEAU", "SOUTE_PORTE_PEAU", "ISSUE_PEAU", "QUEUE_", "KARMAN_"), PEAU))
''', '''            (("PEAU_", "PC_TOLE", "PP_PEAU", "SOUTE_PORTE_PEAU", "ISSUE_PEAU", "QUEUE_", "KARMAN_"), PEAU),
            (("PC_", "PP_CAISSON", "ISSUE_REBORD", "VITRE_HUBLOT_CADRE_"), dict(petit3=5.0, surface3=25.0)))      # portes ouvertes, au troisieme niveau : la porte de cabine relevee etait en lambeaux
'''),
])
