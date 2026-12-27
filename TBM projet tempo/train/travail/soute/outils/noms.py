import sys; sys.dont_write_bytecode=True
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); L=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    c=np.array([o.matrix_world@v.co for v in o.data.vertices]); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; a,b=c.min(0),c.max(0)
    if a[2]<-74 and b[1]>-26: L.append((o.name,o.get("module","-"),o.get("os","-"),a.round(1).tolist(),b.round(1).tolist()))
for l in sorted(L): print(*l)
