import sys, json; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
sys.dont_write_bytecode = True
import cotes_aile as G
from cotes_aile import y_haut, y_bas
h = lambda x, a: [x, float(y_haut(x, a)), a]; b = lambda x, a: [x, float(y_bas(x, a)), a]; DGA = [.352, .576, -.738]
V = [dict(nom="g_opercule", centre=[205, -3.9, -167.3], dir=[.3, -1, .35], large=12, taille=1100),
     dict(nom="g_operc_ras", centre=b(204.6, -167.4), dir=[.9, -.35, -.5], large=9, taille=1100),
     dict(nom="g_jh", centre=h(221, float(G.AILERON_H(221)) - .2), dir=DGA, large=5, taille=1100),
     dict(nom="g_jhi", centre=h(202, float(G.AILERON_H(202)) - .4), dir=DGA, large=7, taille=1100),
     dict(nom="g_jhe", centre=h(237.6, float(G.AILERON_H(237.6)) - .4), dir=DGA, large=7, taille=1100),
     dict(nom="g_jb", centre=b(214, float(G.AILERON_B0(214)) - .3), dir=[.25, -1, -.25], large=8, taille=1100),
     dict(nom="g_jbav", centre=b(214, float(G.AILERON_B0(214)) - .3), dir=[.35, -.7, .74], large=8, taille=1100),
     dict(nom="g_dessous", centre=b(217, -167), dir=[-.35, -.75, .55], large=62, taille=1500),
     dict(nom="g_dep", centre=h(190, float(G.SPOILER_AR(190))), dir=DGA, large=7, taille=1100),
     dict(nom="g_dep_ras", centre=h(172, float(G.SPOILER_AR(172))), dir=[.2, .2, -1], large=8, taille=1100),
     dict(nom="g_dep_ens", centre=h(173, float(G.SPOILER_AR(173))), dir=DGA, large=60, taille=1700),
     dict(nom="g_tab", centre=h(214.5, float(G.TAB_H(214.5))), dir=DGA, large=5, taille=1100),
     dict(nom="g_tab_i", centre=h(202, float(G.TAB_H(202))), dir=DGA, large=5, taille=1100),
     dict(nom="g_dga", centre=h(218, -171), dir=DGA, large=52, taille=1900),
     dict(nom="g_bas15", centre=h(218, -168), dir=DGA, large=30, taille=1300, etat="aileron:-15"),
     dict(nom="g_haut12", centre=h(218, -168), dir=DGA, large=30, taille=1300, etat="aileron:12"),
     dict(nom="g_bas15d", centre=h(218, -168), dir=DGA, large=30, taille=1300, etat="aileron:-15", cote="d")]
json.dump(V, open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils/gau.json", "w"), indent=0); print(len(V))
