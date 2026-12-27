# pieces interieures qui ressortent des carenages : points hors de la face vue, loin des bords libres
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); I=.0254
def lit(o):
    me=o.data; me.calc_loop_triangles(); V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); T=np.array([t.vertices[:] for t in me.loop_triangles]); M=np.array([me.materials[t.material_index].name.split(".")[0] for t in me.loop_triangles]); return X,T,M
C=[o for o in bpy.data.objects if o.type=="MESH" and (o.name.startswith("KARMAN_CARENAGE_A") or o.name.startswith("KARMAN_CARENAGE_DE") or o.name in("KARMAN_COIN_CARENAGE","KARMAN_PORTE_OXY_PANNEAU"))]
P,F,n=[],[],0
for o in C:
    X,T,M=lit(o); k=np.isin(M,["fuselage_ext","ventre_ext"])|np.char.startswith(M.astype(str),"fuselage_ext"); P.append(X); F+= (T[k]+n).tolist(); n+=len(X)
P=np.concatenate(P); F=np.array(F); arb=BVHTree.FromPolygons(P.tolist(),F.tolist())
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH" or not o.name.startswith("KARMAN") or o in C or "VIS" in o.name or "PURGE" in o.name: continue
    X,T,M=lit(o); Q=[]
    for t in T:
        A,B,D=X[t]; L=max(np.linalg.norm(A-B),np.linalg.norm(B-D),np.linalg.norm(A-D)); m=int(np.clip(np.ceil(L/.35),1,14))
        for i in range(m+1):
            for j in range(m+1-i): Q.append(A+(B-A)*i/m+(D-A)*j/m)
    Q=np.unique(np.round(np.array(Q),3),axis=0); H=[]
    for q in Q:
        r=arb.find_nearest(Vector(q),.6)
        if r[0] is None: continue
        d=Vector(q)-r[0]; h=d.dot(r[1])
        if h>.004 and d.length<h*1.02+.002: H.append((h,q))      # pied a l'interieur d'une face, du cote de l'exterieur
    if H: H.sort(key=lambda t:-t[0]); print("DEPASSE %-32s %4d points, au plus %.3f"%(o.name,len(H),H[0][0]),[tuple(np.round(h[1],1).tolist()) for h in H[::max(1,len(H)//6)]][:7])
    else: print("ok      %-32s %d points"%(o.name,len(Q)))
