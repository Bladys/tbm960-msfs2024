import bpy,sys,os,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"src","fuselage"))
import mouvement_fus as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
def L(n):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices])@M[:3,:3].T+M[:3,3]; o.data.calc_loop_triangles(); return np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254,[tuple(x.vertices) for x in o.data.loop_triangles]
G,g=L("PP_GARNITURE_HAUT"); H,h=L("PP_HABILLAGE_CLAIR"); bh=BVHTree.FromPolygons(H.tolist(),h); nm=None
for a in np.arange(.14,.27,.01):
    E=K.etat(pilote=float(a))["PORTE_PILOTE"]; Ei=np.linalg.inv(E); W=G@E[:3,:3].T+E[:3,3]; b=BVHTree.FromPolygons(W.tolist(),g); q=b.overlap(bh)
    if not q: print("Z %.2f rien"%a); continue
    ia=sorted({i for t,_ in q for i in g[t]}); ib=sorted({i for _,t in q for i in h[t]}); r=[]
    for P,t in ((W[ia],bh),(H[ib],b)):
        for p in P:
            x=t.find_nearest(p.tolist()); r.append(((p-np.array(x[0]))@np.array(x[1]),*p.round(2)))
    m=min(r); lo=np.array(m[1:]); f=Ei[:3,:3]@lo+Ei[:3,3]; print("Z %.2f triangles %d enfonce %.3f en %s ; porte fermee %s"%(a,len(q),-m[0],lo,f.round(2)))
