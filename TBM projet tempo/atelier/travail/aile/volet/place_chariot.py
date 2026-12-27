# -*- coding: utf-8 -*-
"""place entre la peau du volet et les pieces du chariot (sommets reels de ens.blend) : distance des points de MVOLET_* du groupe VOLET ou des galets a la peau, par bande de t"""
import sys, os
sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/ens.blend")
import cotes_aile as G, pieces_aile_volet as V
np.set_printoptions(suppress=True,precision=1,linewidth=200)
SU=V.SU; IN=.0254
def pts(o):
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
for k,R,t0,t1 in (("I",G.RAIL_I,5.,36.),("E",G.RAIL_E,-36.,-5.)):
    print("=== rail",k)
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if o.type!="MESH" or not o.name.startswith("MVOLET") or o.get("os","") in ("AILE",""): continue
        q=R.sht(pts(o)); m=(q[:,2]>t0)&(q[:,2]<t1)&(q[:,0]>-140)&(q[:,0]<80)&(q[:,1]>200)
        if not m.any(): continue
        q=q[m]; T=V.T0[k]; best=None; r=[]
        for s,h,t in q:
            c=SU.ligne(SU.q,T+t)[:SU.NA+SU.NR+SU.NC]; d=np.hypot(c[:,0]-s,c[:,1]-h); i=int(d.argmin()); n=SU.ligne(SU.n,T+t)[i,:2]; e=float((np.array([s,h])-c[i])@n); r.append(e)
        r=np.array(r); i=int(r.argmax()); print("%-28s %-14s t %.0f a %.0f ; plus pres de la peau : %.1f mm (dehors > 0) en s %.0f h %.0f t %.0f"%(o.name,o.get("os"),q[:,2].min(),q[:,2].max(),r[i],*q[i])," ; points a moins de 3 mm sous la peau ou dehors :",int((r>-3).sum()))
for s in (-126,-110,-97,-80,-60,-40,-20,0,20,40,60,76): print("s",s,"haut I t=25 :",round(SU.haut(s,V.T0["I"]+25),1),"rail 471 :",round((471**2-s*s)**.5,1), " | haut E t=-30:", round(SU.haut(s,V.T0["E"]-30),1) if s>-88 else None, "rail 290:",round((290**2-s*s)**.5,1))
