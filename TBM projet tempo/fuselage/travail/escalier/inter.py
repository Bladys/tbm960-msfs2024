# croisements de surfaces (triangles) entre mes pieces et les autres groupes, dans plusieurs etats : robuste aux coques ouvertes
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); ouv=A[1]; PAS=[float(x) for x in A[2].split(",")]; TOUS=len(A)>3 and "tous" in A[3:]; IN=.0254; P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or "os" not in o: continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    if len(t): P.append((o.name,o["os"] if o["os"] in K.GROUPES else "FUSELAGE",o.get("module",""),c,t))
M_=[p for p in P if p[2]=="escalier"]; print("INTER",len(M_),"pieces du module,",len(P),"en tout"); V={}
for e in PAS:
    M=K.etat(**{ouv:e}); X={}
    def arbre(p):
        if p[0] not in X: m=M[p[1]]; c=p[3]@m[:3,:3].T+m[:3,3]; X[p[0]]=(c,BVHTree.FromPolygons(c.tolist(),p[4].tolist()),c.min(0),c.max(0))
        return X[p[0]]
    for i,p in enumerate(M_):
        a=arbre(p)
        for q in P:
            if q[0]==p[0] or (q[2]=="escalier" and q[0]<p[0]): continue
            if q[1]==p[1] and not TOUS: continue
            b=arbre(q)
            if np.any(a[2]>b[3]) or np.any(b[2]>a[3]): continue
            r=a[1].overlap(b[1])
            if r:
                w=np.array([a[0][p[4][k[0]]].mean(0) for k in r]); V.setdefault((p[0],q[0]),[]).append((e,len(r),w.min(0),w.max(0)))
for (a,b),L in sorted(V.items(),key=lambda kv:-max(x[1] for x in kv[1])):
    w=max(L,key=lambda x:x[1]); print("INTER %-24s %-24s %4d paires a %.2f, zone (%.1f %.1f %.1f)-(%.1f %.1f %.1f) ; etats %s"%(a,b,w[1],w[0],*w[2],*w[3]," ".join("%.2f"%x[0] for x in L)))
print("INTER fin",len(V))
