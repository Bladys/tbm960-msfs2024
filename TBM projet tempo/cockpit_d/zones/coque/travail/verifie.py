# -*- coding: utf-8 -*-
"""verifie.py (Blender) : controles de la livraison, sur sortie/coque_bas.blend tel que depose. Ne reecrit que controle.json."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail")
from monte import *
import controle, livraison
bpy.ops.wm.open_mainfile(filepath=Z + "sortie/coque_bas.blend")
try: controle.tout("coque")
except SystemExit as e: print("controle :", e)
try: print("livraison :", livraison.defauts("coque", [o for o in coll("BAS").objects if o.type == "MESH"]))
except SystemExit as e: print("livraison :", e)
