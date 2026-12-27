# sansblender.py : importe pieces_fus_empennage hors de Blender (modules de Blender remplaces par des coquilles) -> E
import sys, types; sys.dont_write_bytecode=True; sys.path.insert(0,"../../src")
for n in ("mathutils","mathutils.bvhtree","mathutils.geometry","geo","formes","tolerie_"): sys.modules.setdefault(n,types.ModuleType(n))
sys.modules["mathutils"].Vector=tuple; sys.modules["mathutils.bvhtree"].BVHTree=object; sys.modules["mathutils.geometry"].tessellate_polygon=None; sys.modules["formes"].repere=None
import numpy as np
try: import tolerie
except Exception: sys.modules["tolerie"]=types.ModuleType("tolerie")
import pieces_fus_empennage as E
E.np=np
