# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''            (("PEAU_AV_",), dict(PEAU, part3=.10)),                               # flancs du nez : les bandes de peinture obliques se cassaient en zigzag
''', '''            (("PEAU_AV_",), dict(PEAU, part3=.10, part4=.06)),                    # flancs du nez : les bandes de peinture obliques se cassaient en zigzag ; plus allegees, une fente s'ouvrait au milieu du toit
'''),
])
