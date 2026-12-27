# -*- coding: utf-8 -*-
"""Distance de l'axe de la bielle droite au corps du verin (maillage du module verin) selon l'abscisse du levier."""
import sys
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def lit(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1); c=c/IN if abs(c).max()<20 else c
    me.calc_loop_triangles(); return c,[tuple(q.vertices) for q in me.loop_triangles],o["os"]
L=[(n,)+lit(n) for n in A[1].split(",")]; print("CONF",[(n,os_) for n,_,_,os_ in L])
c0=-1; P0=K._pt(K.m_porte(c0,K.ouverture(c0)),K.accroche(c0))
for X in [float(q) for q in A[2].split(",")]:
    t="CONF levier x %.2f"%X
    for k in (1,.5,.25,.1,.06,.03,.015,0):
        M=K.etat(k,None,0,0); a=K._pt(M["PORTE_D"],P0); b=K._pt(M["ARBRE_PORTES"],np.array(K.bout_manivelle(c0,0))); b=np.array([X,b[1],b[2]]); l=np.linalg.norm(b-a); best=(9,0,"")
        for n,c,T_,os_ in L:
            m=np.asarray(M[os_]); w=c@m[:3,:3].T+m[:3,3]; h=BVHTree.FromPolygons(w.tolist(),T_)
            for z in np.linspace(1.2,l-.3,60):
                p=a+(b-a)*z/l; r=h.find_nearest(Vector(p)); s=1 if (Vector(p)-r[0]).dot(r[1])>=0 else -1
                if s*r[3]<best[0]: best=(s*r[3],z,n)
        t+=" | %.3g: %.2f (z %.1f)"%(k,best[0],best[1])
    print(t)
