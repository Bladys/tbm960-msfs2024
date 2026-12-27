# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0])
remplace("exporter_fus.py", [
('''(("CABINE_PAROIS_POSTE", "CABINE_PYLONE", "CABINE_DISJONCTEURS"), dict(part3=.06, part4=.05, petit3=2.6, surface3=5.0)), ''', '''(("CABINE_PAROIS_POSTE", "CABINE_PYLONE", "CABINE_DISJONCTEURS", "CABINE_EXTINCTEUR"), dict(part3=.12, part4=.05, petit3=2.6, surface3=5.0)), '''),
('''    if nom in BOUCHONS and q > 2: SRC[nom]''', '''    if nom == "EQ_GRILLE_FOND" and q > 2: E.VIS[nom] = np.ones(len(SRC[nom].data.polygons), bool)      # sans la grille, tout le fond se voit
    if nom in BOUCHONS and q > 2: SRC[nom]'''),
])
