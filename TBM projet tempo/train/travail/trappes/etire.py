import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
for n in A[1].split(","):
    o=bpy.data.objects[n]; me=o.data; uv=me.uv_layers[0].data; me.calc_loop_triangles(); R=[]
    for t in me.loop_triangles:
        P=np.array([me.vertices[i].co for i in t.vertices])/IN; U=np.array([uv[l].uv for l in t.loops])
        e1,e2=P[1]-P[0],P[2]-P[0]; a=np.linalg.norm(np.cross(e1,e2))/2
        if a<1e-9: continue
        x=e1/np.linalg.norm(e1); y=e2-(e2@x)*x; y/=np.linalg.norm(y); M=np.array([[e1@x,e1@y],[e2@x,e2@y]]); J=np.linalg.solve(M,np.array([U[1]-U[0],U[2]-U[0]])); s=np.linalg.svd(J,compute_uv=False); R.append((a,s[0],s[1],me.materials[me.polygons[t.polygon_index].material_index].name,P.mean(0)))
    a=np.array([r[0] for r in R]); s0=np.array([r[1] for r in R]); s1=np.array([r[2] for r in R]); med=np.median(np.sqrt(s0*s1)); print("ETI",n,"aire",a.sum().round(2),"echelle mediane",med)
    r=s0/np.maximum(s1,1e-9); k=r>1.6; print("ETI   part etiree >1.6 :",(a[k].sum()/a.sum()).round(3))
    for i in np.argsort(-a*(r>1.6))[:14]: print("ETI     aire %.3f  s %.2f %.2f  %s  %s"%(a[i],s0[i]/med,s1[i]/med,R[i][3],np.round(R[i][4],2)))
