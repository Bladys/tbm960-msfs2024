# -*- coding: utf-8 -*-
"""Charge les modules de pieces (copie d'essai par defaut, src=avion pour les sources du moment) sans Blender : bpy et bmesh sont remplaces par des simulacres."""
import sys, os
from unittest.mock import MagicMock
R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"; sys.path.insert(0, R + "/cables_moteur/travail"); sys.path.insert(0, R + ("/avion/src" if "src=avion" in sys.argv else "/essais/cables_moteur/src"))
for m in ("bpy", "bmesh", "mathutils.bvhtree", "mathutils.kdtree"): sys.modules.setdefault(m, MagicMock())
sys.path.append(R + "/moteur/travail"); import mathutils_np; sys.modules["mathutils"] = sys.modules["mathutils.geometry"] = mathutils_np
sys.dont_write_bytecode = True
import geo; geo.SENS_SUIT = True
import numpy as np, math
import pieces_moteur as PM, pieces_alentour as PA, pieces_bati as PB
S = lambda q: (round(float(q[0]), 2), round(float(q[1]), 2), round(float(-3.85 - q[2]), 2))
