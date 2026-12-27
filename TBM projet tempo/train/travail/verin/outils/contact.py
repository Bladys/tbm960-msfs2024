# detail d'un contact : points de la surface de A entres dans B, et l'inverse, avec leurs positions dans l'etat modelise (H et T)
# blender --background --python contact.py -- <blend> NOM_A NOM_B "etat;etat" [pas=.06] [jeu=0]      etat = sortie,compression|air,braquage
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; Q=dict(a.split("=",1) for a in A[4:]); PAS=float(Q.get("pas",".06")); JEU=float(Q.get("jeu","0")); IN=.0254
bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    return dict(nom=n,os=o["os"],c=c,t=t,bvh=BVHTree.FromPolygons(c.tolist(),t.tolist()),lo=c.min(0),hi=c.max(0))
def dedans(b,v):
    n=0; o=Vector(v); d=Vector((.3713,.7319,.5714)).normalized()
    while n<60:
        h=b.ray_cast(o,d)
        if h[0] is None: break
        n+=1; o=h[0]+d*1e-4
    return n%2==1
P=[lit(A[1]),lit(A[2])]
for et in A[3].split(";"):
    s,c,b=et.split(","); M=K.etat(float(s),None if c=="air" else float(c),float(b),0)
    for p,q in ((P[0],P[1]),(P[1],P[0])):
        T=np.linalg.inv(M[q["os"]])@M[p["os"]]; w=p["c"]@T[:3,:3].T+T[:3,3]; tr=p["t"]; m=np.minimum.reduce([w[tr[:,i]] for i in range(3)]); X=np.maximum.reduce([w[tr[:,i]] for i in range(3)]); k=np.nonzero(np.all((X>q["lo"]-JEU)&(m<q["hi"]+JEU),1))[0]; R=[]
        for i in k:
            a,b_,d=w[tr[i]]; a0,b0,d0=p["c"][tr[i]]; l=max(np.linalg.norm(b_-a),np.linalg.norm(d-b_),np.linalg.norm(a-d)); n=max(1,min(40,int(np.ceil(l/PAS))))
            for x in range(n+1):
                for y in range(n+1-x):
                    v=a+(b_-a)*x/n+(d-a)*y/n
                    if np.any(v<q["lo"]-JEU) or np.any(v>q["hi"]+JEU): continue
                    r=q["bvh"].find_nearest(Vector(v),max(JEU,.6))
                    if r[0] is None: continue
                    e=(Vector(v)-r[0]).length; D=dedans(q["bvh"],v)
                    if D or e<JEU: R.append((-e if D else e,*(a0+(b0-a0)*x/n+(d0-a0)*y/n),*v))
        if not R: print("etat",et,p["nom"],"dans",q["nom"],": rien"); continue
        R=np.array(R); i=R[:,0].argmin(); f=lambda z: "x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f"%(z[:,0].min(),z[:,0].max(),z[:,1].min(),z[:,1].max(),z[:,2].min(),z[:,2].max())
        T1=lambda z: (np.c_[z,np.ones(len(z))]@K.H2T.T)[:,:3]
        print("etat",et,p["nom"],"dans",q["nom"],"%d points, pire %.3f"%(len(R),R[i,0])); print("   au repos H",f(R[:,1:4]),"| T",f(T1(R[:,1:4])),"| pire H",np.round(R[i,1:4],2),"T",np.round(T1(R[i:i+1,1:4])[0],2)); print("   dans l'autre, au repos H",f(R[:,4:7]),"| T",f(T1(R[:,4:7])),"| pire H",np.round(R[i,4:7],2),"T",np.round(T1(R[i:i+1,4:7])[0],2))
