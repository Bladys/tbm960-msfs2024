# -*- coding: utf-8 -*-
"""pour le debord de peau de l'echancrure interieure : par tranche de s, piece la plus haute (h - peau) dans la bande t = 13..36, pieces du chariot et pieces fixes au repos"""
import sys
sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/ens.blend")
import cotes_aile as G, pieces_aile_volet as V
SU=V.SU; IN=.0254
def tris(o):
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; P=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); return P,t.reshape(-1,3)
rng=np.random.default_rng(0)
def sem(P,t,d=2.0):
    A=P[t]*25.4; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)/2; n=np.maximum(1,(ar/(d*d)).astype(int)); k=np.repeat(np.arange(len(t)),n); u=rng.random((len(k),2)); m=u.sum(1)>1; u[m]=1-u[m]; return (A[k,0]+u[:,:1]*(A[k,1]-A[k,0])+u[:,1:]*(A[k,2]-A[k,0]))/25.4
bins=np.arange(-130,90,10)
for k,R,t0,t1 in (("I",G.RAIL_I,13.,36.),("E",G.RAIL_E,-36.,-13.)):
    res={}
    for o in bpy.data.objects:
        if o.type!="MESH" or o.name.startswith("VOLET_"): continue
        P,t=tris(o); q=R.sht(sem(P,t)) if len(t) else None
        if q is None: continue
        m=(q[:,2]>t0)&(q[:,2]<t1)&(q[:,0]>-130)&(q[:,0]<90)&(q[:,1]>(380 if k=="I" else 215))&(q[:,1]<(480 if k=="I" else 315))
        if not m.any(): continue
        q=q[m]; e=np.array([h-SU.haut(s,V.T0[k]+tt) if s>-128 else np.nan for s,h,tt in q])
        for b in bins:
            z=(q[:,0]>=b)&(q[:,0]<b+10)
            if z.any() and np.nanmax(e[z])>-14: res.setdefault(b,[]).append((round(float(np.nanmax(e[z])),1),o.name,o.get("os"),round(float(q[z][np.nanargmax(e[z]),2]),0)))
    print("===",k,"h - peau (mm) ; > -3,5 : gene le debord")
    for b in bins: print("s %4d..%4d"%(b,b+10),[x for x in sorted(res.get(b,[]),reverse=True)[:7]])
