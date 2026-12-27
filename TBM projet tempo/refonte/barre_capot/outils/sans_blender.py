# -*- coding: utf-8 -*-
"""Les fonctions de geometrie des sources (numpy seul) sans lancer Blender : bpy et bmesh sont remplaces par des objets vides, mathutils par faux/mathutils.   import sans_blender as SB ; P = SB.P (pieces_capot)"""
import sys, os
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
for n in ("bpy", "bmesh"): sys.modules.setdefault(n, MagicMock())
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "faux"))            # mathutils minimal, en numpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "avion", "src"))
import pieces_capot as P
