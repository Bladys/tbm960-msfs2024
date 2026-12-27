import bpy, bmesh, sys, numpy as np
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
for o in bpy.data.objects:
    if o.type!="MESH" or not o.name.startswith("TRAPPE"): continue
    bm=bmesh.new(); bm.from_mesh(o.data); e=[e for e in bm.edges if len(e.link_faces)!=2]
    if e:
        print("BORD",o.name,len(e))
        for x in e:
            p=o.matrix_world@((x.verts[0].co+x.verts[1].co)/2); print("BORD   ",np.round(tuple(p),3), "L",round(x.calc_length(),4),"faces",len(x.link_faces))
