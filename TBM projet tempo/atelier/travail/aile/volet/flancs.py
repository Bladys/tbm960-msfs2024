# -*- coding: utf-8 -*-
"""face exterieure des carenages mobiles pres de la peau : t extreme, par tranche de s et de profondeur sous l'intrados"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_volet as V
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); SU=V.SU; IN=.0254; rng=np.random.default_rng(0)
def ech(o,d=1.2):
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; P=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); A=P[t.reshape(-1,3)]*25.4; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)/2; n=np.maximum(1,(ar/(d*d)).astype(int)); k=np.repeat(np.arange(len(A)),n); u=rng.random((len(k),2)); m=u.sum(1)>1; u[m]=1-u[m]; return np.r_[P*25.4,A[k,0]+u[:,:1]*(A[k,1]-A[k,0])+u[:,1:]*(A[k,2]-A[k,0])]/25.4
for k,R,sg in (("E",G.RAIL_E,1),("I",G.RAIL_I,-1)):
    o=bpy.data.objects["MVOLET_CARENAGE_MOBILE_"+k]; q=np.asarray(R.sht(ech(o))); sb=SU.s_bf(V.VE-.6 if k=="E" else V.VI+.6); print("==",k,"s",q[:,0].min().round(1),q[:,0].max().round(1),"t",q[:,2].min().round(2),q[:,2].max().round(2),"BF du volet",round(sb,1))
    T=V.T0[k]; b=np.array([SU.bas(s,T+t) if 3<s<sb-1 else np.nan for s,t in zip(q[:,0],np.clip(q[:,2],-31,21))]); p=q[:,1]-b
    for s0 in range(5,int(sb),30):
        L=[]
        for p0,p1 in ((-2,3),(-5,-2),(-8,-5),(-11,-8),(-14,-11),(-17,-14),(-20,-17),(-30,-26)):
            m=(q[:,0]>=s0)&(q[:,0]<s0+30)&(p>=p0)&(p<p1); L.append("%s"%(round(float((q[m,2]*sg).max()*sg),2) if m.any() else "--"))
        print("s %3d..%3d "%(s0,s0+30)," ".join("%7s"%x for x in L))
