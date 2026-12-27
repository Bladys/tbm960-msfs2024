# -*- coding: utf-8 -*-
# surfaces confondues (scintillement) et pieces en double autour du train ; inventaire ; jeux des trappes fermees
import sys, time
sys.dont_write_bytecode=True
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet/TBM960_ENSEMBLE.blend")
SC=bpy.context.scene; C=bpy.data.objects["COMMANDES"]; IN=.0254; t0=time.time()
def pose(**k):
    for a,b in k.items(): C[a]=type(C[a])(b)
    C.update_tag(); SC.frame_set(70); bpy.context.view_layer.update()
def charge(o,dg):
    e=o.evaluated_get(dg); me=e.data
    if not me.polygons: return None
    n=len(me.vertices); v=np.zeros(3*n,np.float32); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); m=np.array(e.matrix_world); v=v@m[:3,:3].T+m[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN
    me.calc_loop_triangles(); f=np.zeros(3*len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get("vertices",f); f=f.reshape(-1,3)
    return v,f
inv=open(T+"inventaire.txt","w",encoding="utf-8")
for nom,et in (("sorti",dict(TRAIN=100,AMORTISSEUR=68)),("rentre",dict(TRAIN=0,AMORTISSEUR=0))):
    pose(**et); dg=bpy.context.evaluated_depsgraph_get(); D={}
    for o in bpy.data.objects:
        if o.type!="MESH" or o.hide_render: continue
        r=charge(o,dg)
        if r is None: continue
        v,f=r; lo,hi=v.min(0),v.max(0)
        if nom=="sorti": inv.write("%s\t%s\tcoll=%s\ttri=%d\tx %.1f/%.1f y %.1f/%.1f a %.1f/%.1f\tmat=%s\n"%(o.name,o.parent.name if o.parent else "-",",".join(c.name for c in o.users_collection),len(f),lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],",".join(g.material.name if g.material else "-" for g in o.material_slots)))
        if hi[2]<-100 or lo[2]>-38 or lo[1]>-3 or hi[1]<-60 or lo[0]>20 or hi[0]<-20: continue
        D[o.name]=(v,f)
    A={n:BVHTree.FromPolygons([Vector(p) for p in v],[tuple(t) for t in f.tolist()]) for n,(v,f) in D.items()}; B={n:(v.min(0),v.max(0)) for n,(v,f) in D.items()}
    out=open(T+"doublons_%s.txt"%nom,"w",encoding="utf-8"); R=[]
    rng=np.random.default_rng(1)
    for n,(v,f) in D.items():
        a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; N=np.cross(b-a,c-a); S=np.linalg.norm(N,axis=1)/2; ok=S>1e-7
        if not ok.any(): continue
        p=S/S.sum(); k=min(4000,max(200,int(S.sum()*8))); i=rng.choice(len(f),k,p=p); u,w=rng.random((2,k)); g=u+w>1; u[g],w[g]=1-u[g],1-w[g]; P=a[i]+(b[i]-a[i])*u[:,None]+(c[i]-a[i])*w[:,None]; Q=N[i]/(2*S[i][:,None]+1e-12); da=S.sum()/k
        z=(P[:,2]>-100)&(P[:,2]<-38)&(P[:,1]<-3); P,Q=P[z],Q[z]
        for m in D:
            if m<=n: continue
            z=np.all((P>B[m][0]-.02)&(P<B[m][1]+.02),1)
            if not z.any(): continue
            h=[]
            for p_,q_ in zip(P[z],Q[z]):
                r=A[m].find_nearest(Vector(p_),.02)
                if r[0] is not None and abs(r[1].dot(Vector(q_)))>.97: h.append((r[3],p_,r[1].dot(Vector(q_))))
            if len(h)*da>.15: R.append((len(h)*da,n,m,np.median([x[0] for x in h]),np.mean([x[1] for x in h],0),np.mean([x[2]>0 for x in h])))
    for s,n,m,d,p,q in sorted(R,key=lambda x:-x[0]): out.write("%.2f in2  %s x %s  ecart median %.4f in  centre (%.1f, %.1f, %.1f)  meme sens %.0f %%\n"%(s,n,m,d,p[0],p[1],p[2],100*q))
    out.close(); print("DOUBLONS",nom,len(R),"%.0f s"%(time.time()-t0),flush=True)
    if nom=="rentre":                                              # affleurement et jeu des trappes fermees : rayons venus du dessous
        J=open(T+"jeux.txt","w",encoding="utf-8")
        tous=[(n,A[n]) for n in A]
        def dessous(x,a):
            best=(None,1e9)
            for n,t in tous:
                if not (B[n][0][0]-.01<x<B[n][1][0]+.01 and B[n][0][2]-.01<a<B[n][1][2]+.01): continue
                r=t.ray_cast(Vector((x,-60,a)),Vector((0,1,0)))
                if r[0] is not None and r[3]<best[1]: best=(n,r[3],r[1])
            return best
        for a in (-45.3,-48.5,-52,-56,-60,-66,-70,-74,-78,-80,-82,-83.5,-86,-88,-91,-92.8,-93.5):
            L=[]; der=None
            for x in np.arange(-8.0,8.001,.02):
                q=dessous(x,a); y=-60+q[1] if q[0] else None
                L.append((round(float(x),2),q[0],y))
            s=[]; 
            for x,n,y in L:
                if not s or s[-1][1]!=n: s.append([x,n,y,x,y])
                else: s[-1][3]=x; s[-1][4]=y
            J.write("a %.1f : "%a+" | ".join("%s x %.2f..%.2f y %.2f..%.2f"%(n,x0,x1,y0 if y0 is not None else 99,y1 if y1 is not None else 99) for x0,n,y0,x1,y1 in s)+"\n")
        for x in (-5,-3,0,3,5):
            L=[]
            for a in np.arange(-43.0,-96,-.02):
                q=dessous(x,a); L.append((round(float(a),2),q[0],-60+q[1] if q[0] else None))
            s=[]
            for a,n,y in L:
                if not s or s[-1][1]!=n: s.append([a,n,y,a,y])
                else: s[-1][3]=a; s[-1][4]=y
            J.write("x %.1f : "%x+" | ".join("%s a %.2f..%.2f y %.2f..%.2f"%(n,a0,a1,y0 if y0 is not None else 99,y1 if y1 is not None else 99) for a0,n,y0,a1,y1 in s)+"\n")
        J.close(); print("JEUX OK","%.0f s"%(time.time()-t0),flush=True)
inv.close()
