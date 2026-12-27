# jeux minimaux entre les pieces du phare et toutes les autres, dans tous les etats
import sys, os
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or "os" not in o or o.name.startswith("ETIQUETTE_"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    if not len(t): continue
    n=max(1,len(c)//(4000 if o.get("module")=="phare" else 2500)); P.append(dict(nom=o.name,os=o["os"],mod=o.get("module",""),arbre=BVHTree.FromPolygons(c.tolist(),t.tolist()),ech=c[::n],lo=c.min(0),hi=c.max(0)))
ET=[("sortie %.2f"%k,(k,None,0,0)) for k in (1,.95,.9,.8,.7,.6,.5,.4,.3,.22,.15,.11,.08,.06,.04,.02,0)]+[("statique",(1,0,0,0)),("comprime",(1,K.ECRASEMENT,0,0)),("comprime +28",(1,K.ECRASEMENT,28,0)),("comprime -28",(1,K.ECRASEMENT,-28,0)),("statique +28",(1,0,28,0)),("statique -28",(1,0,-28,0))]
moi=[p for p in P if p["mod"]=="phare"]; eux=[p for p in P if p["mod"]!="phare"]; best={}; LIM=1.2
for nom,et in ET:
    M=K.etat(*et); G={g:np.linalg.inv(m) for g,m in M.items()}
    for p in moi:
        for q in eux:
            if p["os"]==q["os"]:
                if nom!=ET[0][0]: continue
            for a,b in ((p,q),(q,p)):
                R=G[b["os"]]@M[a["os"]]; c=a["ech"]@R[:3,:3].T+R[:3,3]; m=np.all((c>b["lo"]-LIM)&(c<b["hi"]+LIM),1)
                for v in c[m]:
                    r=b["arbre"].find_nearest(Vector(v),LIM)
                    if r[0] is None: continue
                    k=(p["nom"],q["nom"]); 
                    if k not in best or r[3]<best[k][0]: best[k]=(r[3],nom,np.round((M[b["os"]]@np.r_[v,1.0])[:3],1).tolist(),p["os"]!=q["os"])
for t,f in (("autres groupes",True),("meme groupe",False)):
    print("==",t)
    for k,v in sorted(((k,v) for k,v in best.items() if v[3]==f),key=lambda x:x[1][0])[:14]: print("JEU %-16s %-26s %.3f in  a %s en %s"%(*k,v[0],v[1],v[2]))
