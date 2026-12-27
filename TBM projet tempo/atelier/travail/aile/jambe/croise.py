# surfaces qui se traversent vraiment (triangles qui se coupent), par etat ; blender --background --python croise.py -- ens.blend etats=... [seul=...]
import sys, os
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
import chemin, famille as FA, file_attente
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouvement as K, cotes_aile as G
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q=dict(a.split("=",1) for a in A[1:]); IN=.0254
E=[dict((k,float(v)) for k,v in (z.split(":") for z in e.split(","))) for e in Q.get("etats","train:0").split("/")]
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o.get("cote","") == "d": continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); P.append(dict(nom=o.name,os=o["os"],mod=o.get("module",""),co=c,tri=t.reshape(-1,3)))
saute=[s for s in Q.get("saute","").split(",") if s]
for et in E:
    M=K.etat(**{**K.CLES,**et}); I=np.linalg.inv(M["JAMBE"]); T={}
    for p in P:
        if p["os"] in K.CHAINES: c=K.deforme(p["os"],{**K.CLES,**et}[K.CHAINES[p["os"]]["cle"]],p["co"],M)
        else: m=M.get(p["os"],np.eye(4)); c=p["co"]@m[:3,:3].T+m[:3,3]
        T[p["nom"]]=(c,BVHTree.FromPolygons(c.tolist(),p["tri"].tolist()),c.min(0),c.max(0))
    print("ETAT",et)
    for i,p in enumerate(P):
        for q in P[i+1:]:
            if "jambe" not in (p["mod"],q["mod"]): continue
            if p["mod"]==q["mod"] and p["os"]==q["os"]: continue
            if any(p["nom"].startswith(s) or q["nom"].startswith(s) for s in saute): continue
            a,b=T[p["nom"]],T[q["nom"]]
            if (a[2]>b[3]).any() or (b[2]>a[3]).any(): continue
            r=a[1].overlap(b[1])
            if not r: continue
            k=np.array(sorted({x for x,_ in r})); c=a[0][p["tri"][k]].mean(1); l=np.array(sorted({y for _,y in r})); d=b[0][q["tri"][l]].mean(1); c=np.concatenate([c,d]); u=(c-I[:3,:3].T@np.zeros(3))@I[:3,:3].T+I[:3,3]-BASE; z=lambda v:"(%.2f %.2f %.2f)"%tuple(v)
            print("  %-28s %-28s %4d couples  H %s..%s   jambe(u,h,d) %s..%s"%(p["nom"],q["nom"],len(r),z(c.min(0)),z(c.max(0)),z(u.min(0)),z(u.max(0))))
