# blender --background --python croise.py -- <joint.blend> <sortie.json> [mode=train|interne] : vrais croisements de triangles (BVH), dans tous les etats du train
# train : pieces du moteur et du capot contre les modules du train ; interne : moteur + capot entre eux (etat 0 seulement)
import sys, json
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q=dict(a.split("=",1) for a in A[2:]); mode=Q.get("mode","train"); IN=.0254; P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    if len(t): P.append(dict(nom=o.name,os=o.get("os","FIXE") if o.get("os") in K.GROUPES else "FIXE",mod=o.get("module","") or ("capot" if o.get("groupe")=="CAPOT" else "moteur"),co=c,tri=t))
RET=[("s%.2f"%k,(k,None,0,0)) for k in (1,.95,.9,.83,.75,.67,.6,.55,.5,.45,.4,.35,.3,.26,.22,.18,.15,.13,.11,.095,.08,.07,.06,.05,.04,.03,.02,.01,0)]
SOL=[("detendu",(1,-K.DETENTE,0,0)),("comprime",(1,K.ECRASEMENT,0,0))]+[("b%+d"%b,(1,0,b,0)) for b in (-28,-20,-12,-6,6,12,20,28)]+[("cb%+d"%b,(1,K.ECRASEMENT,b,0)) for b in (-28,-14,14,28)]
E=RET+SOL if mode=="train" else RET[:1]; vus={}; moi=("capot","moteur")
def arbre(p,M):
    c=p["co"]@M[:3,:3].T+M[:3,3]; return BVHTree.FromPolygons(c.tolist(),p["tri"].tolist()),c
fixes={}
for nom,et in E:
    M=K.etat(*et); T={}
    for i,p in enumerate(P):
        if p["os"]=="FIXE":
            if i not in fixes: fixes[i]=arbre(p,M["FIXE"] if "FIXE" in M else np.eye(4))
            T[i]=fixes[i]
        elif mode=="train": T[i]=arbre(p,M[p["os"]])
    L=sorted(T)
    for x,i in enumerate(L):
        for j in L[x+1:]:
            p,q=P[i],P[j]
            if mode=="train":
                if (p["mod"] in moi)==(q["mod"] in moi): continue
                if p["os"]=="FIXE" and q["os"]=="FIXE" and nom!=E[0][0]: continue
            elif not (p["mod"] in moi and q["mod"] in moi): continue
            ci,cj=T[i][1],T[j][1]
            if (ci.min(0)>cj.max(0)).any() or (cj.min(0)>ci.max(0)).any(): continue
            R=T[i][0].overlap(T[j][0])
            if not R: continue
            R=np.array(R); a=ci[p["tri"][R[:,0]]]; b=cj[q["tri"][R[:,1]]]; sa=np.ptp(a,axis=1).max(1); sb=np.ptp(b,axis=1).max(1); c=np.where((sa<sb)[:,None],a.mean(1),b.mean(1)); k=(p["nom"],q["nom"]); lo,hi=c.min(0),c.max(0)
            v=vus.setdefault("|".join(k),dict(n=0,etats=[],lo=[99]*3,hi=[-99]*3)); v["n"]=max(v["n"],len(R)); v["etats"].append(nom); v["lo"]=np.minimum(v["lo"],lo).round(2).tolist(); v["hi"]=np.maximum(v["hi"],hi).round(2).tolist()
json.dump(vus,open(A[1],"w"),indent=0); print("CROISE",len(vus),"couples")
