# jeu minimal entre mes pieces et les autres, sur tous les etats, avec un echantillonnage serre des surfaces (points tous les ~.12 in)
# blender --background --python jeu.py -- <mon blend> <autre blend ou -> [max=.35] [a=NOM,NOM] [b=NOM,NOM]
import sys, os
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; Q=dict(a.split("=",1) for a in A[2:]); MAX=float(Q.get("max",".35")); IN=.0254; PAS=float(Q.get("pas",".14"))
def charge(f,moi):
    bpy.ops.wm.open_mainfile(filepath=f); L=[]
    for o in bpy.data.objects:
        if o.type!="MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o: continue
        me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
        if not len(t): continue
        a,b,d=c[t[:,0]],c[t[:,1]],c[t[:,2]]; l=np.maximum.reduce([np.linalg.norm(b-a,axis=1),np.linalg.norm(d-b,axis=1),np.linalg.norm(a-d,axis=1)]); S=[c]
        for i in np.nonzero(l>PAS)[0]:
            n=int(np.ceil(l[i]/PAS)); u=[(x/n,y/n) for x in range(n+1) for y in range(n+1-x)]; u=np.array(u); S.append(a[i]+u[:,:1]*(b[i]-a[i])+u[:,1:]*(d[i]-a[i]))
        L.append(dict(nom=o.name,os=o["os"] if o["os"] in K.GROUPES else "FIXE",co=np.vstack(S),bvh=BVHTree.FromPolygons(c.tolist(),t.tolist()),lo=c.min(0),hi=c.max(0),moi=moi))
    return L
P=charge(A[0],True); R=P if A[1]=="-" else charge(A[1],False)
fa=[x for x in Q.get("a","").split(",") if x]; fb=[x for x in Q.get("b","").split(",") if x]
P=[p for p in P if not fa or any(p["nom"].startswith(x) for x in fa)]; R=[p for p in R if not fb or any(p["nom"].startswith(x) for x in fb)]
ET=[("s%.2f"%k,(k,None,0,0)) for k in np.r_[np.linspace(1,.2,17),np.linspace(.18,0,13)]]+[("det",(1,-K.DETENTE,0,0)),("stat",(1,0,0,0)),("comp",(1,K.ECRASEMENT,0,0))]+[("b%+d"%b,(1,0,b,0)) for b in (-28,-20,-10,10,20,28)]
V={}
if Q.get("fixes"): ET=ET[:1]
if Q.get("etats"): ET=[(x,(float(x.split(",")[0]),None if x.split(",")[1]=="air" else float(x.split(",")[1]),float(x.split(",")[2]),0)) for x in Q["etats"].split(";")]
for nom,e in ET:
    M=K.etat(*e)
    for p in P:
        for q in R:
            if (p["os"]==q["os"] and not (Q.get("fixes") and nom==ET[0][0])) or (Q.get("fixes") and p["os"]!=q["os"]) or p["nom"]==q["nom"] or (A[1]=="-" and p["nom"]>q["nom"]): continue
            T=np.linalg.inv(M[q["os"]])@M[p["os"]]; c=p["co"]@T[:3,:3].T+T[:3,3]; k=np.all((c>q["lo"]-MAX)&(c<q["hi"]+MAX),1)
            if not k.any(): continue
            m=9.;w=None
            for v in c[k]:
                r=q["bvh"].find_nearest(Vector(v),MAX)
                if r[0] is None: continue
                d=(Vector(v)-r[0]).length; s=(Vector(v)-r[0]).dot(r[1])
                if s<0 and d>1e-4: d=-d
                if d<m: m=d; w=v
            if w is not None:
                g=(M[q["os"]]@np.r_[w,1.])[:3]; V.setdefault((p["nom"],q["nom"]),[]).append((m,nom,np.round(g,1).tolist()))
for k,L in sorted(V.items(),key=lambda kv:min(x[0] for x in kv[1])):
    m=min(L,key=lambda x:x[0]); print("JEU %-24s %-24s %+.2f a %-6s en %s"%(k[0],k[1],m[0],m[1],m[2]))
