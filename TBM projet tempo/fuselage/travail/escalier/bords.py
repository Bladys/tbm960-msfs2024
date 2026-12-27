# aretes ouvertes d'un objet : positions H
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); me=bpy.data.objects[A[1]].data
from collections import Counter
C=Counter(tuple(sorted(k)) for p in me.polygons for k in p.edge_keys)
for k,n in C.items():
    if n!=2: a,b=(np.array(me.vertices[i].co)/.0254 for i in k); print("BORD",n,np.round([a[0],a[2],-a[1]],4),np.round([b[0],b[2],-b[1]],4))
