import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import surface_fuselage as S, cotes_fuselage as F
bpy.ops.wm.open_mainfile(filepath=A[1]); np.set_printoptions(precision=2,suppress=True,linewidth=220)
for n in ("PEAU_AV_G","PEAU_AV_D"):
    o=[o for o in bpy.data.objects if o.name.startswith(n)][0]; me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); ln=np.empty(3*len(me.loops)); me.corner_normals.foreach_get("vector",ln); ln=ln.reshape(-1,3); ln=np.stack([ln[:,0],ln[:,2],-ln[:,1]],1); R=[]
    for p in me.polygons:
        q=v[list(p.vertices)]; c=q.mean(0)
        if abs(c[0])>2.5 or c[2]>-91 or c[2]<-97.3 or c[1]<10 or p.normal[2]<.2: continue
        k=np.cross(q[1]-q[0],q[2]-q[0]); k/=np.linalg.norm(k)
        for li,vi in zip(p.loop_indices,p.vertices): R.append((round(float(np.degrees(np.arccos(np.clip(ln[li]@k,-1,1)))),1),np.round(v[vi],2).tolist(),np.round(c,2).tolist(),round(float(np.sqrt(max(p.area,0))/F.IN),2)))
    R.sort(key=lambda r:-r[0]); print("PLI",n,len(R),"coins ; ecart normale lissee / facette : max",R[0][0]); [print("PLI   ",r) for r in R[:9]]
