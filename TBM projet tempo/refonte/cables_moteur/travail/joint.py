import bpy, sys, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
D={}
for n in A[2].split(","):
    o=bpy.data.objects.get(n)
    if o is None: print("absent",n); continue
    P=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])/.0254; D[n]=np.stack([P[:,0],P[:,2],-P[:,1]],1); print(n,len(P),D[n].min(0).round(2),D[n].max(0).round(2))
np.savez(A[1],**D)
