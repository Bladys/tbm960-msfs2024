# -*- coding: utf-8 -*-
# coupes planes de l'avion assemble autour des portes, trappes fermees et ouvertes ; ecrit coupes.json
import sys, json, time, os
sys.dont_write_bytecode=True
import bpy, numpy as np
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet/TBM960_ENSEMBLE.blend")
SC=bpy.context.scene; C=bpy.data.objects["COMMANDES"]; IN=.0254; t0=time.time(); S=[]
def pose(**k):
    for a,b in k.items(): C[a]=type(C[a])(b)
    C.update_tag(); SC.frame_set(70); bpy.context.view_layer.update()
def charge(o,dg):
    e=o.evaluated_get(dg); me=e.data
    if not me.polygons: return None
    n=len(me.vertices); v=np.zeros(3*n,np.float32); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); m=np.array(e.matrix_world); v=v@m[:3,:3].T+m[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN
    me.calc_loop_triangles(); f=np.zeros(3*len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get("vertices",f); return v,f.reshape(-1,3)
PL=[("a",z,(-10,10,-34,-8)) for z in (-45.6,-46.5,-47.7,-49,-51,-54,-57,-60,-62.6,-65,-67,-70,-73.3,-76,-79,-82,-84,-85.75,-87,-88,-90,-92,-93.5)]+[("x",z,(-97,-41,-34,-8)) for z in (-5.5,-4,-2,0,2,4,5.5)]+[("a",-44.5,(-10,10,-34,-8))]
for nom,et in (("ferme",dict(TRAIN=0,AMORTISSEUR=0)),("ouvert",dict(TRAIN=100,AMORTISSEUR=68)),("mi",dict(TRAIN=15,AMORTISSEUR=0))):
    pose(**et); dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type!="MESH" or o.hide_render: continue
        r=charge(o,dg)
        if r is None: continue
        v,f=r; lo,hi=v.min(0),v.max(0)
        if hi[2]<-98 or lo[2]>-40 or hi[1]<-36 or lo[1]>-7 or lo[0]>12 or hi[0]<-12: continue
        for ax,z,(u0,u1,y0,y1) in PL:
            if nom=="mi" and ax=="x": continue
            k=2 if ax=="a" else 0; q=0 if ax=="a" else 2
            if not lo[k]<z<hi[k]: continue
            d=v[f][:,:,k]-z; g=(d>0).sum(1); w=(g>0)&(g<3); P=v[f[w]]; D=d[w]
            if not len(P): continue
            seg=[]
            for p,e in zip(P,D):
                L=[]
                for i in range(3):
                    j=(i+1)%3
                    if (e[i]>0)!=(e[j]>0): t=e[i]/(e[i]-e[j]); m=p[i]+(p[j]-p[i])*t; L.append((round(float(m[q]),3),round(float(m[1]),3)))
                if len(L)==2 and max(L[0][0],L[1][0])>u0 and min(L[0][0],L[1][0])<u1 and max(L[0][1],L[1][1])>y0 and min(L[0][1],L[1][1])<y1: seg.append([L[0],L[1]])
            if seg: S.append(dict(etat=nom,axe=ax,z=z,piece=o.name,seg=seg))
    print("COUPES",nom,len(S),"%.0f s"%(time.time()-t0),flush=True)
json.dump(S,open(T+"coupes.json","w"))
print("COUPES OK",flush=True)
