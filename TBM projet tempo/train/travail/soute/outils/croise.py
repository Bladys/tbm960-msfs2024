# croisements exacts de surfaces entre mon module et tous les autres, dans tous les etats : croise.py -- <blend> [module=soute] [etats=tout|sol|retrait]
import bpy, sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
from mathutils.bvhtree import BVHTree
import cotes_train as K
a=sys.argv[sys.argv.index("--")+1:]; Q=dict(x.split("=",1) for x in a[1:] if "=" in x); MOD=Q.get("module","soute"); bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254; P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_"): continue
    me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([tuple(x.vertices) for x in me.loop_triangles])
    if len(t): P.append(dict(nom=o.name,os=o.get("os","FIXE") if o.get("os") in K.GROUPES else "FIXE",mien=(o.name in Q["seul"].split(",")) if "seul" in Q else o.get("module","")==MOD,co=c,tri=t))
M_=[p for p in P if p["mien"]]; X=[p for p in P if not p["mien"]]; print("miens",len(M_),"autres",len(X),"dont mobiles",sum(p["os"]!="FIXE" for p in X))
def arbre(c,t): return BVHTree.FromPolygons(c.tolist(),t.tolist())
for p in M_: p["b"]=arbre(p["co"],p["tri"]); p["lo"],p["hi"]=p["co"].min(0),p["co"].max(0)
RET=[("sortie %.2f"%k,(k,None,0,0)) for k in (1,.9,.75,.6,.5,.4,.3,.22,.15,.11,.08,.06,.04,.02,0)]; SOL=[("detendu",(1,-K.DETENTE,0,0)),("statique",(1,0,0,0)),("comprime",(1,K.ECRASEMENT,0,0)),("braquage +28",(1,0,28,0)),("braquage -28",(1,0,-28,0)),("comprime +28",(1,K.ECRASEMENT,28,0)),("comprime -28",(1,K.ECRASEMENT,-28,0))]
BRQ=[("braq %+d"%b,(1,0,b,0)) for b in range(-28,29,2)]+[("comp %+d"%b,(1,K.ECRASEMENT,b,0)) for b in range(-28,29,7)]+[("det %+d"%b,(1,-K.DETENTE,b,0)) for b in range(-28,29,7)]
E=dict(retrait=RET,sol=SOL,tout=RET+SOL,braq=BRQ)[Q.get("etats","tout")]; vus={}
for k,(nom,et) in enumerate(E):
    G=K.etat(*et)
    for q in X:
        if q["os"]=="FIXE" and k: continue
        R=np.array(G[q["os"]]) if q["os"]!="FIXE" else np.eye(4); c=q["co"]@R[:3,:3].T+R[:3,3]; lo,hi=c.min(0),c.max(0); b=None
        for p in M_:
            if np.any(lo>p["hi"]) or np.any(hi<p["lo"]): continue
            if b is None: b=arbre(c,q["tri"])
            L=p["b"].overlap(b)
            if L:
                z=np.array([p["co"][p["tri"][i]].mean(0) for i,_ in L]); w=np.array([c[q["tri"][j]].mean(0) for _,j in L]); s=np.where((np.ptp(p["co"][p["tri"][[i for i,_ in L]]],axis=1).max(1)<np.ptp(c[q["tri"][[j for _,j in L]]],axis=1).max(1))[:,None],z,w); vus.setdefault((p["nom"],q["nom"]),[]).append((len(L),nom,s.min(0),s.max(0)))
for (a_,b_),L in sorted(vus.items()):
    w=max(L,key=lambda x:x[0]); print("CROISE %-22s %-24s %4d paires a %-13s x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f  %d etat(s) : %s"%(a_,b_,w[0],w[1],w[2][0],w[3][0],w[2][1],w[3][1],w[2][2],w[3][2],len(L),", ".join(x[1] for x in L[:5])))
print("TOTAL",len(vus))
