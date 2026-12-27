# coupe d'un objet du .blend par un plan a = constante : segments (x, y) et finition, pres d'un point
import sys, bpy, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I=.0254
noms=a[1].split(","); ab=[float(q) for q in a[2].split(",")]; cx,cy,r=(float(q) for q in a[3].split(",")); out=a[4]
R=[]
for n in noms:
    o=bpy.data.objects[n]; me=o.data; me.calc_loop_triangles(); V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); mats=[m.name for m in me.materials]
    N=np.array([c.vector[:] for c in me.corner_normals]); N=np.stack([N[:,0],N[:,2],-N[:,1]],1)
    for t in me.loop_triangles:
        P=X[list(t.vertices)]; Nn=N[list(t.loops)]
        for q in ab:
            z=P[:,2]-q; 
            if z.min()>0 or z.max()<0: continue
            S=[]
            for i in range(3):
                j=(i+1)%3
                if z[i]*z[j]<0: u=z[i]/(z[i]-z[j]); S.append((P[i]+u*(P[j]-P[i]),Nn[i]+u*(Nn[j]-Nn[i])))
            if len(S)==2:
                g=np.cross(P[1]-P[0],P[2]-P[0]); g/=max(np.linalg.norm(g),1e-12)
                if min(np.hypot(s[0][0]-cx,s[0][1]-cy) for s in S)<r: R.append([noms.index(n),q,t.material_index,*S[0][0],*S[1][0],*S[0][1],*S[1][1],*g]); 
np.save(out,np.array(R)); print("segments",len(R),{n:[m.name for m in bpy.data.objects[n].data.materials] for n in noms})
