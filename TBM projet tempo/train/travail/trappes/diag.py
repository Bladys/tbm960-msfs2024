# -*- coding: utf-8 -*-
"""Detail des contacts : points penetrants, en H, dans le repere de la porte fermee ou de l'arbre au repos, et finition de la face touchee."""
import sys, os
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
import pieces_train_trappes as T
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def lit(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=[tuple(x.vertices) for x in me.loop_triangles]; m=[me.materials[me.polygons[x.polygon_index].material_index].name if me.materials else "" for x in me.loop_triangles]
    vm={}
    for f,q in zip(t,m):
        for v in f: vm.setdefault(v,q)
    return dict(nom=n,os=o.get("os"),co=c,tri=t,mat=m,vm=vm,arbre=BVHTree.FromPolygons(c.tolist(),t))
def local(os_,p):
    """point H de l'etat de repos -> repere parlant"""
    if os_ in ("PORTE_G","PORTE_D"):
        c=1 if os_[-1]=="G" else -1; q=(np.linalg.inv(T.ouvre(c))@np.r_[p,1])[:3]; u=T.xch(q[2])-c*q[0]; return "u %.2f v %.2f a %.2f"%(u,q[1]-T.y_peau(q[0],q[2]),q[2])
    if os_=="ARBRE_PORTES": q=p-np.array(K.ARBRE); return "dy %.2f da %.2f x %.2f"%(q[1],q[2],q[0])
    if os_.startswith("BIELLE_PORTE"):
        c=1 if os_[-1]=="G" else -1; p0,p1=K._pt(T.ouvre(c),K.accroche(c)),np.array(K.bout_manivelle(c,0)); z=(p1-p0)/np.linalg.norm(p1-p0); return "z %.2f r %.2f (L %.2f)"%((p-p0)@z,np.linalg.norm((p-p0)-((p-p0)@z)*z),np.linalg.norm(p1-p0))
    return "H %.2f %.2f %.2f"%tuple(p)
C={}
for s in A[1:]:
    a,b,k=s.split(":"); 
    for n in (a,b):
        if n not in C: C[n]=lit(n)
    k=k.split(","); M=K.etat(float(k[0]),None if len(k)<2 else float(k[1]),0 if len(k)<3 else float(k[2]),0)
    print("DIAG",s)
    for p,q in ((C[a],C[b]),(C[b],C[a])):
        R=np.linalg.inv(M[q["os"]])@M[p["os"]]; c=p["co"]@R[:3,:3].T+R[:3,3]; L=[]
        lo,hi=q["co"].min(0)-.01,q["co"].max(0)+.01
        for i in np.nonzero(np.all((c>lo)&(c<hi),1))[0]:
            r=q["arbre"].find_nearest(Vector(c[i])); d=(Vector(c[i])-r[0]).dot(r[1])
            if d<-.02:
                n=0;o_=Vector(c[i]);di=Vector((.3713,.7319,.5714)).normalized()
                while n<40:
                    h=q["arbre"].ray_cast(o_,di)
                    if h[0] is None: break
                    n+=1;o_=h[0]+di*1e-4
                if n%2: L.append((-d,i,r[2],np.array(r[0])))
        L.sort(key=lambda x:-x[0]); print("DIAG   sommets de %s dans %s : %d"%(p["nom"],q["nom"],len(L)))
        vus=[]
        for d,i,f,pr in L:
            w=p["co"][i]
            if any(np.linalg.norm(w-x)<.25 for x in vus): continue
            vus.append(w); H=(M[p["os"]]@np.r_[w,1])[:3]; print("DIAG     %.2f in  H %s | %s : %s (%s) | %s : %s (%s)"%(d,np.round(H,2),p["nom"],local(p["os"],w),p["vm"].get(i,"?"),q["nom"],local(q["os"],pr),q["mat"][f]))
            if len(vus)>=7: break
