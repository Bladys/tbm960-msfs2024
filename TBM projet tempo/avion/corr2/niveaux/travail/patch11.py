# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''            (("CABINE_PAROIS_POSTE",), dict(part3=.14, part4=.05, petit3=8.0, surface3=30.0)), (("CABINE_PYLONE",), dict(part3=.06, petit3=8.0, surface3=30.0)),
''', '''            (("CABINE_PAROIS_POSTE", "CABINE_PYLONE", "CABINE_DISJONCTEURS"), dict(part3=.06, part4=.05, petit3=2.6, surface3=5.0)),      # bas du poste, vu par la porte pilote ouverte : comme au deuxieme niveau
'''),
])
