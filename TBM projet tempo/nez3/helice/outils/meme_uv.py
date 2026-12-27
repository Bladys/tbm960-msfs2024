import bpy,sys,numpy as np
A=sys.argv[sys.argv.index("--")+1:]; R=[]
for f in A[:2]:
    bpy.ops.wm.open_mainfile(filepath=f); d={}
    for o in bpy.data.objects:
        if o.type=="MESH":
            me=o.data; u=np.zeros(len(me.loops)*2,np.float32); 
            if me.uv_layers: me.uv_layers.active.data.foreach_get("uv",u)
            v=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); d[o.name]=(u,v)
    R.append(d)
dif=[]
for n in sorted(set(R[0])|set(R[1])):
    if n not in R[0] or n not in R[1]: dif.append(n+" absent"); continue
    (u,v),(a,b)=R[0][n],R[1][n]
    if len(u)!=len(a) or len(v)!=len(b): dif.append("%s taille %d->%d"%(n,len(v)//3,len(b)//3)); continue
    e=max(np.abs(u-a).max() if len(u) else 0,np.abs(v-b).max() if len(v) else 0)
    if e>1e-6: dif.append("%s ecart %.2e"%(n,e))
print("UVCMP",len(R[0]),len(R[1]),"differents :",dif)
