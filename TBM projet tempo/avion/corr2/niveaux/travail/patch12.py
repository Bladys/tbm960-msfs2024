# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''for n in BOUCHONS:
    for q in (3, 4): SRC[n]["petit%d" % q] = SRC[n]["surface%d" % q] = 0.0
for n, o in SRC.items():
    for k, v in next((d for debuts, d in REGLAGES if n.startswith(debuts)), {}).items(): o[k] = v
''', '''for n, o in SRC.items():
    for k, v in next((d for debuts, d in REGLAGES if n.startswith(debuts)), {}).items(): o[k] = v
for n in BOUCHONS:
    for q in (3, 4): SRC[n]["petit%d" % q] = SRC[n]["surface%d" % q] = 0.0
'''),
('''petit3=0.0, surface3=0.0, niv=4)),                           # cadre''', '''petit3=0.0, surface3=0.0, niv=4)),      # cadre'''),
])
