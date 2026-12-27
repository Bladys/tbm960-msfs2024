# -*- coding: utf-8 -*-
import sys, bpy, numpy as np
sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, cotes_aile as G
def hull(P):
    i=np.lexsort((P[:,1],P[:,0])); f=lambda o,a,b:(P[a,0]-P[o,0])*(P[b,1]-P[o,1])-(P[a,1]-P[o,1])*(P[b,0]-P[o,0])
    def demi(L):
        r=[]
        for k in L:
            while len(r)>1 and f(r[-2],r[-1],k)<=.5: r.pop()
            r.append(k)
        return r[:-1]
    return demi(list(i))+demi(list(i[::-1]))
np.set_printoptions(suppress=True,precision=1,linewidth=200)
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/ens.blend")
for n,R in (("MVOLET_CARENAGE_MOBILE_I",G.RAIL_I),("MVOLET_CARENAGE_MOBILE_C",G.RAIL_C),("MVOLET_CARENAGE_MOBILE_E",G.RAIL_E),("MVOLET_CARENAGE_FIXE_I",G.RAIL_I),("MVOLET_CARENAGE_FIXE_C",G.RAIL_C),("MVOLET_CARENAGE_FIXE_E",G.RAIL_E)):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; P=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; q=R.sht(P); h=hull(q[:,:2]); print(n,"t",q[:,2].min().round(1),q[:,2].max().round(1)); print("   enveloppe (s,h,t)",q[h].round(0).astype(int).tolist())
