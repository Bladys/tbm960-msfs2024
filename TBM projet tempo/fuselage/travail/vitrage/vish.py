import bpy, sys, json, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); R=[]
for n in ("VITRE_PB_VIS","VITRE_DROITE_VIS","VITRE_PILOTE_VIS"):
    o=bpy.data.objects[n]; me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=(v@M[:3,:3].T+M[:3,3])/.0254; H=np.stack([v[:,0],v[:,2],-v[:,1]],1)
    p=list(range(len(H)))
    def r(i):
        while p[i]!=i: p[i]=p[p[i]]; i=p[i]
        return i
    for e in me.edges:
        a,b=r(e.vertices[0]),r(e.vertices[1]); p[a]=b
    g={}
    for i in range(len(H)): g.setdefault(r(i),[]).append(i)
    C=[H[k].mean(0) for k in g.values()]; print(n,len(C),len(H)); R+=[c.round(3).tolist() for c in C]
json.dump(R,open(A[1],"w")); print(len(R))
