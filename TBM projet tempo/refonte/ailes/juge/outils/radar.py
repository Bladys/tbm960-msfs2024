# -*- coding: utf-8 -*-
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI))); os.environ["FAMILLE"] = "aile"
sys.path.insert(0, R + "/atelier/commun")
B = R + "/essais/juge_ailes/projet/TBM960_AILES.blend"
import runpy
for n, c, d, l in (("radar_oreille_avant", "178,-2,-128", ".45,.35,1", "30"), ("radar_oreille_dessus", "178,0,-130", ".15,1,.25", "30"), ("winglet_bande", "247,9,-156", "-.4,.3,1", "14")):
    sys.argv = ["blender", "--", B, R + "/ailes/juge/images/radar", "nom=" + n, "centre=" + c, "dir=" + d, "large=" + l, "focale=70", "taille=1200", "ech=32"]
    try: runpy.run_path(R + "/atelier/commun/voir.py", run_name="__main__")
    except SystemExit: pass
