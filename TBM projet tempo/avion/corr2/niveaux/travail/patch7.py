# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0].replace("src/fuselage/", "src/"))
remplace("exporter_moteur.py", [('''import sys, os, math, json, time, shutil
''', '''import sys, os, re, math, json, time, shutil
''')])
remplace("exporter_train.py", [('''import sys, os
sys.dont''', '''import sys, os, re, json
sys.dont''')])
