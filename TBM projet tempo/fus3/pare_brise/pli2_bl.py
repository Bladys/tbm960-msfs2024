import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import surface_fuselage as S, cotes_fuselage as F
bpy.ops.wm.open_mainfile(filepath=A[1]); np.set_printoptions(precision=2,suppress=True,linewidth=220); AX={}
for n in ("PEAU_AV_G","PEAU_AV_D"):
    o=[o for o in bpy.data.objects if o.name.startswith(n)][0]; me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); ln=np.empty(3*len(me.loops)); me.corner_normals.foreach_get("vector",ln); ln=ln.reshape(-1,3); ln=np.stack([ln[:,0],ln[:,2],-ln[:,1]],1); R=[]
    for p in me.polygons:
        q=v[list(p.vertices)]; c=q.mean(0); s=p.area**.5/F.IN
        if abs(c[0])>3.5 or c[2]>-90 or c[2]<-98.5 or c[1]<10 or s<.16: continue
        k=np.array([p.normal[0],p.normal[2],-p.normal[1]])
        if k[1]<.2: continue
        for li,vi in zip(p.loop_indices,p.vertices):
            R.append((float(np.degrees(np.arccos(np.clip(ln[li]@k,-1,1)))),v[vi],c,s))
            if abs(v[vi][0])<.03: AX.setdefault(n,[]).append((round(float(v[vi][2]),2),round(float(c[2]),2),ln[li].copy()))
    R.sort(key=lambda r:-r[0]); print("PLI",n,len(R),"coins de vraies facettes ; ecart normale lissee / facette : max %.1f, moyenne %.1f"%(R[0][0],np.mean([r[0] for r in R]))); [print("PLI   %.1f sommet %s facette %s cote %.2f"%(r[0],np.round(r[1],2).tolist(),np.round(r[2],2).tolist(),r[3])) for r in R[:5]]
for z in AX.get("PEAU_AV_G",[]): print("PLI axe G a %.2f (facette a %.2f) normale"%z[:2],np.round(z[2],3).tolist())
for z in AX.get("PEAU_AV_D",[]): print("PLI axe D a %.2f (facette a %.2f) normale"%z[:2],np.round(z[2],3).tolist())
