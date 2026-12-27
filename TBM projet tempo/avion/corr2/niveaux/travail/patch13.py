# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''for n in BOUCHONS:
    for q in (3, 4): SRC[n]''', '''for n in [x for x in BOUCHONS if x in SRC]:
    for q in (3, 4): SRC[n]'''),
('''arete=(0, 3.0, 7.0, 14, 30), mini=(1, .198, .040, .009, .0025))''', '''arete=(0, 3.0, 7.0, 14, 30), mini=(1, .195, .040, .009, .0025))'''),
])
