import bpy,sys,numpy as np
A=sys.argv[sys.argv.index("--")+1:]; R=[]
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); d={}
    for o in bpy.data.objects:
        if o.type=="MESH": c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",c); M=np.array(o.matrix_world); d[o.name]=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    R.append(d)
a,b=R; print("DIFF objets",len(a),len(b),set(a)^set(b))
for n in a:
    if n in b and (a[n].shape!=b[n].shape or np.abs(a[n]-b[n]).max()>1e-6): print("DIFF",n,a[n].shape,b[n].shape,"max %.3f mm"%(np.linalg.norm(a[n]-b[n],axis=1).max()*1000) if a[n].shape==b[n].shape else "")
