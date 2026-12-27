# -*- coding: utf-8 -*-
"""Les vues peintes du juge (tour 5), memes cameras. bl vues_juge.py -- <TBM960_AILES.blend> <dossier d'images> [option=valeur de voir_z ...]"""
import sys, os, runpy
ICI = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; D = A[1]; os.makedirs(D, exist_ok=True)
for n, c, d, l in (("winglet_bande", "247,9,-156", "-.4,.3,1", 14), ("winglet_bande_ext", "248,9,-160", "1,.15,.35", 16)) if "bande=1" in A else (("radar_oreille_avant", "178,-2,-128", ".45,.35,1", 30), ("radar_oreille_dessus", "178,0,-130", ".15,1,.25", 30), ("winglet_bande", "247,9,-156", "-.4,.3,1", 14), ("winglet_bande_ext", "248,9,-160", "1,.15,.35", 16), ("feux", "240,4,-138", "6,4,17", 9.5), ("bout_dessus", "240,5,-142", "0,1,.3", 18), ("bout_avant", "238,5,-145", "30,8,79", 44)):
    sys.argv = ["blender", "--", A[0], D, "nom=" + n, "centre=" + c, "dir=" + d, "large=%g" % l, "focale=70", "taille=1200", "ech=32"] + [x for x in A[2:] if x != "bande=1"]
    try: runpy.run_path(ICI + "/voir_z.py", run_name="__main__")
    except SystemExit: pass
    except Exception as e: print("rate", n, e)
