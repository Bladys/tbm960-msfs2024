# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''    NV.ANGLE = 42 if q < 4 else 80                                                # dernier niveau, moins de 50 pixels de haut : presque tout est lisse, un tiers de sommets en moins
''', '''    NV.ANGLE = (42, 42, 42, 60, 80)[q]                                            # de loin, seules les aretes tres vives restent nettes : jusqu'a un quart de sommets en moins
'''),
('''NIV = dict(seuils=(70, 30, 11, 3.5, 0), petit=(0, .7, 2.6, 9, 26), surface=(0, .35, 5, 60, 500), arete=(0, 3.0, 7.0, 14, 30), mini=(1, .20, .040, .009, .0025))''', '''NIV = dict(seuils=(70, 30, 11, 3.5, 0), petit=(0, .7, 2.6, 9, 26), surface=(0, .35, 5, 60, 500), arete=(0, 3.0, 7.0, 14, 30), mini=(1, .198, .040, .009, .0025))'''),
])
