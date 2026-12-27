# -*- coding: utf-8 -*-
import sys, bpy, numpy as np, bmesh
sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, cotes_aile as G
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); o=bpy.data.objects["VOLET_CORPS"]; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6); M=o.matrix_world
n=0
for e in b.edges:
    if len(e.link_faces)!=2:
        n+=1; P=[M@v.co for v in e.verts]; q=G.RAIL_I.sht(np.array([[p.x,p.z,-p.y] for p in P])/.0254)
        if n<40: print(len(e.link_faces),np.round(q[0],2).tolist(),np.round(q[1],2).tolist())
print("aretes",n)
