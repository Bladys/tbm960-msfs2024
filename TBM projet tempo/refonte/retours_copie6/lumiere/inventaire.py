import bpy, sys, json, numpy as np
D=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=D+"/fus/fus1.blend"); R=[]
for o in bpy.data.objects:
    if o.type!="MESH" or not len(o.data.polygons): continue
    me=o.data; c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",c); M=np.array(o.matrix_world); w=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; h=np.c_[w[:,0],w[:,2],-w[:,1]]/.0254
    R.append(dict(n=o.name,atlas=o.get("atlas"),os=o.get("os"),jumeau=bool(o.get("jumeau")),mn=[round(float(x),1) for x in h.min(0)],mx=[round(float(x),1) for x in h.max(0)],f=len(me.polygons),id=np.allclose(M,np.eye(4))))
json.dump(R,open(D+"/fus/inventaire.json","w"),indent=0); print("inventaire",len(R))
