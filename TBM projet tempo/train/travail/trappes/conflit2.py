# -*- coding: utf-8 -*-
"""Jeu entre la bielle droite (axe, rayon .18 a retrancher) et tout le verin, sur son maillage, pour des positions d'accroche et de levier essayees en memoire."""
import sys, math, itertools
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; c=-1
L=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.get("module")!="verin" or o.get("os") not in ("VERIN_CORPS","VERIN_TIGE"): continue
    me=o.data; q=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",q); B=np.array(o.matrix_world); q=q.reshape(-1,3)@B[:3,:3].T+B[:3,3]; q=np.stack([q[:,0],q[:,2],-q[:,1]],1)/IN; me.calc_loop_triangles(); L.append((o.name,o["os"],BVHTree.FromPolygons(q.tolist(),[tuple(t.vertices) for t in me.loop_triangles])))
print("CONF pieces",[n for n,_,_ in L])
def cale():
    D=K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c)); K._REPOS[c]=math.degrees(math.atan2(D[2]-K.ARBRE[2],K.ARBRE[1]-D[1])); K.L_BIELLE[c]=float(np.linalg.norm(K._bout(c,0)-D)); K.COURSE[c]=K._fermeture(c)
for u,v,x in [tuple(map(float,s.split(","))) for s in A[1:]]:
    K.BIELLE_PORTE[c]=dict(u=u,v=v); K.MANIVELLE_X[c]=x; cale(); pire=(9,)
    for phi in list(np.linspace(92,108.5,23)):
        J=K.rx(phi,K.PIVOT); s=K.angle_arbre(phi); d=K.angle_porte(c,s); p1=K._pt(J,K.AXE_VERIN); o=np.array(K.VERIN_AR); p0=np.array(K.AXE_VERIN); V=K._vers(o,p0-o,p1-o); Tg=K._tr((p1-o)/np.linalg.norm(p1-o)*(np.linalg.norm(p1-o)-np.linalg.norm(p0-o)))@V; I={"VERIN_CORPS":np.linalg.inv(V),"VERIN_TIGE":np.linalg.inv(Tg)}
        a=K._pt(K.m_porte(c,d),K.accroche(c)); b=K._bout(c,s); l=np.linalg.norm(b-a)
        for n,os_,h in L:
            for z in np.linspace(.9,l-.5,40):
                p=Vector(K._pt(I[os_],a+(b-a)*z/l)); r=h.find_nearest(p)
                if r[0] is None: continue
                e=(1 if (p-r[0]).dot(r[1])>=0 or r[3]>.8 else -1)*r[3]
                if e<pire[0]: pire=(e,n,phi,z)
    b=K._bout(c,K.COURSE_ARBRE); A_=K.accroche(c); d=K.angle_porte(c,K.COURSE_ARBRE)
    print("CONF u %.2f v %.2f levier x %.2f : course droite %.1f (gauche %.1f), porte a %.2f deg en fin de course, bielle %.2f, entraxe ferme %.2f | jeu axe-verin %.2f (%s, jambe %.1f, z %.1f) -> tube r .18 : %.2f"%(u,v,x,K.COURSE[c],K.COURSE[1],d,K.L_BIELLE[c],np.linalg.norm(b-A_),*pire,pire[0]-.18))
