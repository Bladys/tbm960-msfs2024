# -*- coding: utf-8 -*-
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_mecavolet as P
from mathutils import Vector
from mathutils.bvhtree import BVHTree
np.set_printoptions(suppress=True, precision=2, linewidth=200)
o = P.leger(P.carenage("E", "mobile"), "ESSAI_E", 50); me = o.data; print("materiaux", [m.name if m else None for m in me.materials], np.bincount([q.material_index for q in me.polygons]))
def compte(o): n = {}; [n.__setitem__(o.data.materials[q.material_index].name, n.get(o.data.materials[q.material_index].name, 0) + 1) for q in o.data.polygons]; return n
o2 = P.pond(P.carenage("E", "mobile"), "ESSAI_E2", 50); print("sans retrait", compte(o2)); print("avec", compte(o))
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); o = bpy.data.objects["MVOLET_CARENAGE_MOBILE_E"]; print("ensemble", compte(o)); o = bpy.data.objects["MVOLET_CARENAGE_MOBILE_C"]; print("ensemble C", compte(o))
