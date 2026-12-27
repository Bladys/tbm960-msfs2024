# plus petits jeux entre mes pieces et les pieces mobiles, dans tous les etats : jeu.py -- <blend> [max=.2] [fixes=1]
import bpy, sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
from mathutils.bvhtree import BVHTree
import cotes_train as K
a=sys.argv[sys.argv.index("--")+1:]; Q=dict(x.split("=",1) for x in a[1:] if "=" in x); LIM=float(Q.get("max",.2)); bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254; M_=[]; X=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_"): continue
    me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([tuple(x.vertices) for x in me.loop_triangles])
    if not len(t): continue
    # points de mesure : sommets, milieux et quarts des aretes longues
    E=np.array([tuple(e.vertices) for e in me.edges]); l=np.linalg.norm(c[E[:,0]]-c[E[:,1]],axis=1); Pt=[c]
    for i,j,q in zip(E[:,0],E[:,1],l):
        if q>.25: n=min(int(q/.12)+1,160); k=np.linspace(0,1,n+1)[1:-1,None]; Pt.append(c[i]*(1-k)+c[j]*k)
    d=dict(nom=o.name,os=o.get("os","FIXE") if o.get("os") in K.GROUPES else "FIXE",co=c,tri=t,pt=np.concatenate(Pt))
    (M_ if o.get("module","")=="soute" else X).append(d)
for p in M_: p["b"]=BVHTree.FromPolygons(p["co"].tolist(),p["tri"].tolist()); p["lo"],p["hi"]=p["co"].min(0),p["co"].max(0)
RET=[("sortie %.2f"%k,(k,None,0,0)) for k in (1,.95,.9,.8,.7,.6,.5,.4,.3,.22,.15,.11,.08,.06,.04,.03,.02,.01,0)]; SOL=[("detendu",(1,-K.DETENTE,0,0)),("statique",(1,0,0,0)),("comprime",(1,K.ECRASEMENT,0,0)),("braq +28",(1,0,28,0)),("braq +14",(1,0,14,0)),("braq -14",(1,0,-14,0)),("braq -28",(1,0,-28,0)),("comp +28",(1,K.ECRASEMENT,28,0)),("comp -28",(1,K.ECRASEMENT,-28,0))]; R_={}
from mathutils import Vector
for k,(nom,et) in enumerate(RET+SOL):
    G=K.etat(*et)
    for q in X:
        if q["os"]=="FIXE" and (k or not Q.get("fixes")): continue
        R=np.array(G[q["os"]]) if q["os"]!="FIXE" else np.eye(4); c=q["pt"]@R[:3,:3].T+R[:3,3]; Ri=np.linalg.inv(R)
        for p in M_:
            m=np.all((c>p["lo"]-LIM)&(c<p["hi"]+LIM),axis=1)
            if not m.any(): continue
            best=(9,None)
            for v in c[m]:
                r=p["b"].find_nearest(Vector(v),min(LIM,best[0]))
                if r[0] is not None and r[3]<best[0]: best=(r[3],v)
            if "b" not in q: q["b"]=BVHTree.FromPolygons(q["co"].tolist(),q["tri"].tolist())
            lo,hi=c.min(0)-LIM,c.max(0)+LIM; z=p["pt"] if "pt" in p else p["co"]; m=np.all((z>lo)&(z<hi),axis=1); w=z[m]@Ri[:3,:3].T+Ri[:3,3]
            for v,v0 in zip(w,z[m]):
                r=q["b"].find_nearest(Vector(v),min(LIM,best[0]))
                if r[0] is not None and r[3]<best[0]: best=(r[3],v0)
            if best[1] is not None:
                kk=(p["nom"],q["nom"])
                if best[0]<R_.get(kk,(9,))[0]: R_[kk]=(best[0],nom,best[1])
for (a_,b_),(d,n,v) in sorted(R_.items(),key=lambda z:z[1][0]): print("JEU %.3f  %-22s %-24s a %-12s en (%.2f, %.2f, %.2f)"%(d,a_,b_,n,*v))
