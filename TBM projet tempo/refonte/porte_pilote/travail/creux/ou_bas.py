import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
IN=.0254
def lit(f):
    bpy.ops.wm.open_mainfile(filepath=f); T={}
    for n in ("PP_GARNITURE_BAS","PP_FERRURES_CADRE","PP_FERRURES_PORTE"):
        o=bpy.data.objects[n]; M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices]); V=V@M[:3,:3].T+M[:3,3]; o.data.calc_loop_triangles(); T[n]=(np.stack([V[:,0],V[:,2],-V[:,1]],1)/IN,[tuple(t.vertices) for t in o.data.loop_triangles])
    return T
N=lit(sys.argv[-2]); A=lit(sys.argv[-1]); Fc=N["PP_FERRURES_CADRE"]; bf=BVHTree.FromPolygons(Fc[0].tolist(),Fc[1])
for nom,T in (("neuf",N),("ancien",A)):
    V,t=T["PP_GARNITURE_BAS"]; b=BVHTree.FromPolygons(V.tolist(),t); q=b.overlap(bf)
    print("OU",nom,len(q)); 
    if q:
        P=V[[t[i] for i,_ in q]]; W=Fc[0][[Fc[1][j] for _,j in q]]; print("OU garniture",P.reshape(-1,3).min(0).round(2),P.reshape(-1,3).max(0).round(2),"ferrure",W.reshape(-1,3).min(0).round(2),W.reshape(-1,3).max(0).round(2))
    k=(np.abs(Fc[0]-[22.1,-4.2,-138.7])<[1.2,1.6,1.6]).all(1); P=Fc[0][k]
    if nom=="neuf": print("OU ferrure ici",len(P),P.min(0).round(2),P.max(0).round(2))
    for p in P[np.argsort(P[:,0])[:12]]: r=b.find_nearest(p.tolist()); print("OU",nom,p.round(2),"signe %.3f"%((p-np.array(r[0]))@np.array(r[1])))
