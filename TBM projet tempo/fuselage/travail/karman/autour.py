# triangles d'un objet autour d'un point : sommets, normale de face, normales de coin
import sys, bpy, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I=.0254; o=bpy.data.objects[a[1]]; c=np.array([float(q) for q in a[2].split(",")]); r=float(a[3]); me=o.data; me.calc_loop_triangles()
V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); N=np.array([k.vector[:] for k in me.corner_normals]); N=np.stack([N[:,0],N[:,2],-N[:,1]],1); mats=[m.name for m in me.materials]; L=[]
for t in me.loop_triangles:
    P=X[list(t.vertices)]; g=np.cross(P[1]-P[0],P[2]-P[0]); ar=np.linalg.norm(g)/2; g=g/max(2*ar,1e-12)
    # distance du point au triangle (approx : echantillon)
    u=np.array([(i/8,j/8) for i in range(9) for j in range(9-i)]); Q=P[0]+u[:,:1]*(P[1]-P[0])+u[:,1:]*(P[2]-P[0]); dd=np.linalg.norm(Q-c,axis=1).min()
    if dd<r: L.append((dd,t.vertices[:],mats[t.material_index],P.round(3).tolist(),g.round(2).tolist(),[round(float(N[k]@g),2) for k in t.loops],round(ar,4)))
for l in sorted(L)[:40]: print("TRI",*l)
