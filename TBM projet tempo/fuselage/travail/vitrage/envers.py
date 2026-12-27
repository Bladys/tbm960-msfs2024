import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
for nom in ("VITRE_PB_VIS","VITRE_DROITE_VIS","VITRE_PILOTE_VIS"):
    o=bpy.data.objects[nom]; me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); me.calc_loop_triangles(); t=np.empty(3*len(me.loop_triangles),int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); g=t[:,0]//16; k=n//16; bad=[]
    for i in range(k):
        q=v[i*16:(i+1)*16]; r=q[:7]; ce=r.mean(0); N=np.cross(r[2]-r[0],r[5]-r[0]); N/=np.linalg.norm(N); N=N if (q[15]-ce)@N>0 else -N; T_=t[g==i]; no=np.cross(v[T_[:,1]]-v[T_[:,0]],v[T_[:,2]]-v[T_[:,0]]); no/=np.linalg.norm(no,axis=1,keepdims=True); d=no@N; h=(q-ce)@N
        if i in (0,60): print(nom,i,"hauteurs",h.round(4).tolist(),"cos",np.sort(d).round(2)[:8].tolist())
        if d.min()<0: bad.append((i,ce.round(1).tolist(),float(d.min().round(2)),int((d<0).sum())))
    print(nom,k,"vis avec un triangle retourne :",len(bad),bad)
