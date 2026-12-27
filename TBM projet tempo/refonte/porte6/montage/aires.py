import bpy,numpy as np,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); R=[]
for o in bpy.data.objects:
    if o.type=="MESH" and o.get("atlas")=="C":
        me=o.data; a=np.empty(len(me.polygons)); me.polygons.foreach_get("area",a); l=me.uv_layers["UVMap"].data; u=np.empty(2*len(l)); l.foreach_get("uv",u); u=u.reshape(-1,2)
        s=np.empty(len(me.polygons),int); n=np.empty(len(me.polygons),int); me.polygons.foreach_get("loop_start",s); me.polygons.foreach_get("loop_total",n)
        A=sum(abs(np.dot(u[i:i+k,0],np.roll(u[i:i+k,1],-1))-np.dot(u[i:i+k,1],np.roll(u[i:i+k,0],-1)))/2 for i,k in zip(s,n)); R.append((A,a.sum()/.0254**2,o.name,len(a)))
R.sort(reverse=True); print("AIRE total uv %.3f surface %.0f in2"%(sum(r[0] for r in R),sum(r[1] for r in R)))
for r in R: print("AIRE %.4f uv %7.0f in2 %5d faces %s"%(r[0],r[1],r[3],r[2]))
