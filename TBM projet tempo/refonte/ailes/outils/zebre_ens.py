# -*- coding: utf-8 -*-
"""rayures, fil et gris des vues du juge sur un fichier maitre. bl zebre_ens.py -- <fichier.blend> [dossier d'images]"""
import sys, os, runpy
ICI = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; D = A[1] if len(A) > 1 else ICI.replace("\\", "/") + "/../images/t5"; os.makedirs(D, exist_ok=True)
for n, c, d, l, k in (("z_bout", "232,4,-145", "53,26,70", 34, "zebre=1"), ("z_pied", "238,4,-144", ".2,1,.3", 26, "zebre=1"), ("fil_pied", "242,5,-146", ".2,1,.3", 20, "fil=1"), ("g_oreille_avant", "178,-2,-128", ".45,.35,1", 30, "gris=1"), ("g_oreille_dessus", "178,0,-130", ".15,1,.25", 30, "gris=1"), ("g_dessous", "238,3,-137", ".1,-1,-.1", 16, "gris=1"), ("g_dessus", "238,5,-145", "0,1,.3", 24, "gris=1")):
    sys.argv = ["blender", "--", A[0], D, "nom=" + n, "centre=" + c, "dir=" + d, "large=%g" % l, "focale=70", "taille=1200", "ech=16", k]
    try: runpy.run_path(ICI + "/voir_z.py", run_name="__main__")
    except SystemExit: pass
    except Exception as e: print("rate", n, e)
