# -*- coding: utf-8 -*-
"""jeu entre la peau du volet (table SU) et les pieces fixes autour du rail interieur (ens.blend), au repos puis pendant la course : par piece fixe et par tranche de t"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/ens.blend")
import cotes_aile as G, pieces_aile_volet as V
sv=V.Surface._couvre_chariot; V.Surface._couvre_chariot=lambda self,jeu=5.0:setattr(self,"bosse",(0,0,0,0)); S0=V.Surface(); V.Surface._couvre_chariot=sv; IN=.0254; I=V.T0["I"]
rng=np.random.default_rng(0)
def sem(o,d=3.0):
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; P=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); A=P[t.reshape(-1,3)]*25.4
    ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)/2; n=np.maximum(1,(ar/(d*d)).astype(int)); k=np.repeat(np.arange(len(A)),n); u=rng.random((len(k),2)); m=u.sum(1)>1; u[m]=1-u[m]; return (A[k,0]+u[:,:1]*(A[k,1]-A[k,0])+u[:,1:]*(A[k,2]-A[k,0]))/25.4
bt=[(16,36),(36,46),(46,60),(60,90),(90,140),(140,200),(200,300),(300,400)]
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH" or o.get("os")!="AILE" or not len(o.data.polygons): continue
    q=G.RAIL_I.sht(sem(o)); m=(q[:,2]>16)&(q[:,2]<400)&(np.hypot(q[:,0],q[:,1])>395)&(np.hypot(q[:,0],q[:,1])<476)&(q[:,0]>-160)&(q[:,0]<60)
    if not m.any(): continue
    q=q[m]; r=[]
    for a,b in bt:
        z=q[(q[:,2]>=a)&(q[:,2]<b)]
        if not len(z): r.append("   -  "); continue
        c=S0.ligne(S0.q,I+(a+b)/2); k=int(c[:,0].argmin()); c=c[:k+1]; n=V.Surface._n2(c); D=z[:,None,:2]-c[None]; j=(D**2).sum(2).argmin(1); e=(D[np.arange(len(z)),j]*n[j]).sum(1); i=int(e.argmin()); r.append("%5.1f(s%.0f)"%(e[i],z[i,0]) if e[i]<40 else ">40")
    if any(x.strip() not in ("-",">40") for x in r): print("%-26s"%o.name,dict(zip(["%d-%d"%x for x in bt],r)))
