# -*- coding: utf-8 -*-
"""Le programme de vues du juge (juge/outils/regarde_juge.py, lu seulement) sur l'essai 5 : memes cameras, memes zebrures. Images dans ailes/images/finalz."""
import sys, os, runpy, math
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(ICI)); os.environ["FAMILLE"] = "aile"; IMG = R + "/ailes/images/finalz"; os.makedirs(IMG, exist_ok=True)
def cam(nom, pos, cible):
    d = [p - c for p, c in zip(pos, cible)]; dist = math.sqrt(sum(x * x for x in d)); return "%s/%s.png;%s;%s;%.2f" % (IMG, nom, ",".join("%g" % v for v in cible), ",".join("%g" % (v / dist) for v in d), dist * 36 / 70)
V = [cam("g_2m_bout_avant", (262, 12, -66), (232, 4, -140)), cam("d_2m_bout_avant", (-262, 12, -66), (-232, 4, -140)), cam("g_30_fin_boudin", (236, 14, -122), (229.5, 3.5, -135)), cam("g_30_winglet_pied_dessous", (246, -13, -143), (240, 2, -156)), cam("g_30_winglet_interieur", (228, 22, -138), (246, 14, -155)), cam("d_30_feux", (-246, 8, -121), (-240, 4, -138)), cam("d_30_palette", (-181, 6, -117), (-174, -3.5, -131))]
Z = [cam("z_dessus_g", (175, 110, -60), (140, -7, -155)), cam("z_dessous_g", (175, -110, -70), (140, -11, -155)), cam("z_bout_g", (285, 30, -75), (232, 4, -145))]
sys.argv = ["blender", "--", R + "/assemblage/aile/projet/TBM960_AILES.blend", IMG + "/g_base.png", "contexte=" + R + "/avion/projet/TBM960_FUSELAGE.blend", "passes=32", "taille=1200x900", "centre=140,-8,-155", "dir=.5,.5,.7", "large=250"] + ["vue%02d=%s" % (i + 1, v) for i, v in enumerate(V)] + ["zvue%d=%s" % (i + 1, v) for i, v in enumerate(Z)]
runpy.run_path(R + "/ailes/juge/outils/regarde_juge.py", run_name="__main__")
