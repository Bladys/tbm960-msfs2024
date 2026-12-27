import sys, os
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[2],A[3]]; sys.dont_write_bytecode=True
import chemin, bpy, numpy as np, miroir as MI
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath=A[0])
for o in [o for o in bpy.data.objects if o.type=="MESH" and "os" in o]:
    if o.get("cote","")=="g": bpy.data.objects.remove(o); continue
    if o.data.users>1: o.data=o.data.copy()
    r=MI.maillage(o.data,o.get("atlas")=="E"); o.matrix_world=Matrix(MI.matrice(np.array(o.matrix_world)).tolist())
    if r>.02: print("RES normales a l'envers",o.name,round(r,3))
bpy.ops.wm.save_as_mainfile(filepath=A[1]); print("RES aile droite ecrite")
