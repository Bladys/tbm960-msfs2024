# -*- coding: utf-8 -*-
"""Copie de trappes.blend avec les normales ponderees de la chaine complete : les rendus montrent alors le modele tel qu'il sera exporte."""
import bpy, sys
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import atlas as AT
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); n=0
for o in list(bpy.data.objects):
    if o.type=="MESH" and len(o.data.polygons) and o.get("normales")!="champ" and "decor" not in o: AT.normales_ponderees(o); n+=1
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print("PONDEREES",n)
