# -*- coding: utf-8 -*-
# collisions du train avec tout l'avion assemble (lecture seule)
import sys, time
sys.dont_write_bytecode=True
import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet/TBM960_ENSEMBLE.blend")
SC=bpy.context.scene; C=bpy.data.objects["COMMANDES"]; IN=.0254; t0=time.time()
def pose(**k):
    for a,b in k.items(): C[a]=type(C[a])(b)
    C.update_tag(); SC.frame_set(70); bpy.context.view_layer.update()
def groupe(o):
    p=o
    while p:
        if p.name.startswith("AXE_") or p.name.startswith("TRAIN_AXE_"): return p.name
        p=p.parent
    return "FIXE"
pose(TRAIN=100,AMORTISSEUR=68)
M=[o for o in bpy.data.objects if o.type=="MESH" and not o.hide_render]
dg=bpy.context.evaluated_depsgraph_get()
D={}
for o in M:
    e=o.evaluated_get(dg); me=e.data
    if not me.polygons: continue
    n=len(me.vertices); v=np.zeros(3*n,np.float32); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)
    me.calc_loop_triangles(); f=np.zeros(3*len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get("vertices",f); f=f.reshape(-1,3)
    D[o.name]=(v,f,groupe(o),[g.material.name if g.material else "-" for g in o.material_slots][:2])
def monde(n):
    e=bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get()); m=np.array(e.matrix_world); v=D[n][0]@m[:3,:3].T+m[:3,3]
    return np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN
MV=[n for n in D if "TRAIN" in [c.name for c in bpy.data.objects[n].users_collection] and D[n][2]!="FIXE"]
FX=[n for n in D if n not in MV]
P0={n:monde(n) for n in D}
def boite(v): return v.min(0),v.max(0)
FX=[n for n in FX if (lambda b:b[0][2]<-30 and b[1][2]>-112 and b[0][1]<2 and b[1][1]>-60)(boite(P0[n]))]
print("MOBILES",len(MV),"FIXES",len(FX),"%.0f s"%(time.time()-t0),flush=True)
AF={n:BVHTree.FromPolygons([Vector(p) for p in P0[n]],[tuple(t) for t in D[n][1].tolist()]) for n in FX}
BF={n:boite(P0[n]) for n in FX}
def prof(va,fa,ta,tb,PA):
    I=np.unique(np.array([p[0] for p in PA])); best=(0,None)
    vi=np.unique(fa[I].ravel())
    if len(vi)>400: vi=vi[np.linspace(0,len(vi)-1,400).astype(int)]
    for i in vi:
        p=Vector(va[i]); r=tb.find_nearest(p)
        if r[0] is None: continue
        s=(p-r[0]).dot(r[1])
        if s<0 and r[3]>best[0]: best=(r[3],tuple(round(float(x),2) for x in p))
    return best
out=open(T+"croise.txt","w",encoding="utf-8"); R={}
ETATS=[(t,0,0) for t in (0,5,10,15,20,25,30,40,50,60,70,80,90,100)]+[(100,68,0),(100,100,0),(100,68,-28),(100,68,28),(100,0,-28),(100,0,28)]
for t,am,br in ETATS:
    pose(TRAIN=t,AMORTISSEUR=am,BRAQUAGE=br); P={n:monde(n) for n in MV}; A={n:BVHTree.FromPolygons([Vector(p) for p in P[n]],[tuple(q) for q in D[n][1].tolist()]) for n in MV}; B={n:boite(P[n]) for n in MV}
    k=0
    for i,a in enumerate(MV):
        for b in FX+MV[i+1:]:
            if b in A and D[a][2]==D[b][2]: continue
            ba,bb=B[a],(B[b] if b in B else BF[b])
            if (ba[0]>bb[1]).any() or (bb[0]>ba[1]).any(): continue
            tb=A[b] if b in A else AF[b]; ov=A[a].overlap(tb)
            if not ov: continue
            pa=prof(P[a],D[a][1],A[a],tb,ov); pb=prof(P[b] if b in P else P0[b],D[b][1],tb,A[a],[(y,x) for x,y in ov]); d=max(pa,pb,key=lambda q:q[0])
            R.setdefault((a,b),{})[(t,am,br)]=(len(ov),round(d[0],3),d[1]); k+=1
    print("ETAT",t,am,br,k,"%.0f s"%(time.time()-t0),flush=True)
for (a,b),E in sorted(R.items(),key=lambda q:-max(v[1] for v in q[1].values())):
    out.write("%s (%s) x %s (%s) : %d etats sur %d\n"%(a,D[a][2],b,D[b][2],len(E),len(ETATS)))
    for e,v in E.items(): out.write("    %s : %d paires, %.3f in en %s\n"%(e,v[0],v[1],v[2]))
out.close(); print("CROISE OK",len(R),"%.0f s"%(time.time()-t0))
