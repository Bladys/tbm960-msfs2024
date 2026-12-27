import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[1],A[2]]; sys.dont_write_bytecode=True
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G
from mathutils.bvhtree import BVHTree
O,n=G.plan_bout("saumon"); n=np.asarray(n,float)/np.linalg.norm(n); X=np.cross(n,[0,1.0,0]); X/=np.linalg.norm(X); Y=np.cross(n,X); Y=Y if Y[1]>0 else -Y; X=np.cross(Y,n); O=np.asarray(O,float)
for z in (.045,.5,1.0,1.5,2.02):
    L=[]
    for x in (-8.28,-6,-4,-2.5,-1,-.02):
        y=8.4
        for _ in range(3): P=O+x*X+y*Y+(z+.04)*n; y+=float(np.ravel(G.y_bas(P[0],np.array([P[2]])))[0])+.055-P[1]
        L.append((round(y,3),round(float(P[0]),2)))
    print("RES z",z,L)
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def maille(nom):
    o=bpy.data.objects[nom]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); return c,t.reshape(-1,3),o["os"]
N=maille("SAUMON_NERVURE"); a=BVHTree.FromPolygons(N[0].tolist(),N[1].tolist())
for nom in ("AILERON_GUIGNOL","AILERON_GUIGNOL_VIS","AILERON_BRAS","COMMANDE_EQUERRES","COMMANDE_RENVOI_EXT"):
    c,t,g=maille(nom); vu=set()
    for et in ({"aileron":-20},{"aileron":0},{"aileron":15}):
        try: M=K.etat(**et).get(g)
        except Exception as x: print("RES",x); continue
        d=c if M is None else c@np.array(M)[:3,:3].T+np.array(M)[:3,3]; l=(d-O)@np.stack([X,Y,n],1); print("RES",nom,et,"X",l.min(0).round(2).tolist(),l.max(0).round(2).tolist())
        for i,j in a.overlap(BVHTree.FromPolygons(d.tolist(),t.tolist())): vu.add(i)
    for i in sorted(vu): p=(N[0][N[1][i]]-O)@np.stack([X,Y,n],1); print("RES   face",i,p.round(2).tolist())
