# -*- coding: utf-8 -*-
"""Etat rentre : affleurement de la peau exterieure des portes, jeu entre les bords libres, bord arriere, longueur des bielles pendant la fermeture."""
import sys
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np, math
import cotes_train as K
from peau_ventre import y_peau
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def lit(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    F=[(tuple(f.vertices),me.materials[f.material_index].name.split(".")[0]) for f in me.polygons]; return c,F
M=K.etat(0,None,0,0)
for c,n in ((1,"G"),(-1,"D")):
    P,F=lit("TRAPPE_PORTE_"+n); m=np.asarray(M["PORTE_"+n]); W=P@m[:3,:3].T+m[:3,3]
    print("FER porte",n,"angle restant (deg)",round(math.degrees(math.acos(min(1,max(-1,(np.trace((np.asarray(M["PORTE_"+n])@K.m_porte(c,K.ouverture(c)))[:3,:3])-1)/2)))),4))
    noir=sorted({i for f,k in F if k=="ventre_noir" and (np.cross(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])[1]<0) and abs(np.cross(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])[1])>.9*np.linalg.norm(np.cross(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])) for i in f})
    v=np.array([W[i][1]-y_peau(W[i][0],W[i][2]) for i in noir]); a=np.array([W[i][2] for i in noir]); x=np.array([W[i][0] for i in noir])
    k=a>K.A_JOINT_PORTE+.05; print("FER   peau devant le pli : ecart au ventre min %.4f max %.4f (%d sommets)"%(v[k].min(),v[k].max(),k.sum()))
    b=(a<K.A_JOINT_PORTE-.05); 
    if b.any(): print("FER   derriere le pli : de %.2f a %.2f"%(v[b].min(),v[b].max()))
    print("FER   bord libre : |x| min %.3f"%abs(x).min(), " a de %.2f a %.2f"%(a.max(),a.min()))
    s=[ (i,W[i]) for i in noir if abs(abs(W[i][0])-K.x_charniere(W[i][2]))<.08]; print("FER   bord charniere : %d sommets, ecart u min %.3f"%(len(s),min(K.x_charniere(q[2])-abs(q[0]) for _,q in s)))
    for k_ in (1,.5,.1,.05,.03,.02,.015,.01,.005,.002,0):
        E=K.etat(k_,None,0,0); a0=K._pt(np.asarray(E["PORTE_"+n]),K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c))); b0=K._pt(np.asarray(E["ARBRE_PORTES"]),np.array(K.bout_manivelle(c,0))); b1=K._pt(np.asarray(E["BIELLE_PORTE_"+n]),np.array(K.bout_manivelle(c,0)))
        print("FER   sortie %.3f  bielle %s : entraxe %.3f (L %.3f), bout de bielle a %.3f de l'oeil du levier"%(k_,n,np.linalg.norm(b0-a0),K.L_BIELLE[c],np.linalg.norm(b1-b0)))
