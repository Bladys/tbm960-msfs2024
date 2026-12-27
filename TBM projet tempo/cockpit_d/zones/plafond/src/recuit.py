# -*- coding: utf-8 -*-
"""recuit.py : reprend la cuisson apres un changement de couleur ou de rugosite, sans rebatir les formes (part de sortie/plafond_haut.blend ; seules les passes touchees sont refaites)."""
import os, sys
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); f = os.path.join(ICI, "..", "sortie", "plafond_haut.blend")
import bpy
bpy.ops.wm.open_mainfile(filepath=f)
from forme import *
import plafonnier as F, cuire
F.finitions(); MA.habille(); cuire.zone("plafond"); print("RECUIT FINI", flush=True)
