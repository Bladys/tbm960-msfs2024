# -*- coding: utf-8 -*-
"""Etat rentre (et fin de fermeture) : hauteur libre au-dessus de la peau de chaque porte, mesuree sur les pieces des autres modules ; carte (x, b)."""
import sys
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
import cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or "os" not in o or o.name.startswith("TRAPPE_") or o.name.startswith("ETIQUETTE"): continue
    if o.get("module") in ("soute","trappes"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    me.calc_loop_triangles(); t=np.array([q.vertices for q in me.loop_triangles]); 
    # points denses : sommets, milieux d'aretes et centres
    T=c[t]; pts=np.vstack([c,T.mean(1),(T[:,0]+T[:,1])/2,(T[:,1]+T[:,2])/2,(T[:,0]+T[:,2])/2]); P.append((o.name,o.get("os"),pts))
from peau_ventre import y_peau
for s in (0,.02,.04,.06,.08,.11,.15):
    M=K.etat(s,None,0,0)
    for c,n in ((1,"G"),(-1,"D")):
        R=np.linalg.inv(np.asarray(M["PORTE_"+n])@K.m_porte(c,K.ouverture(c)))            # vers le repere de la porte fermee
        G={}
        for nom,os_,pts in P:
            m=R@np.asarray(M.get(os_,np.eye(4))); q=pts@m[:3,:3].T+m[:3,3]; k=(c*q[:,0]>.02)&(c*q[:,0]<K.x_charniere(q[:,2]) )&(q[:,2]<K.A_AVANT)&(q[:,2]>K.A_ARRIERE); q=q[k]
            if not len(q): continue
            y0=np.array([y_peau(a,b) for a,b in zip(q[:,0],q[:,2])]) if len(q)<4000 else np.array([y_peau(a,b) for a,b in zip(q[:,0],q[:,2])]); v=q[:,1]-y0; f=v<1.6; q,v=q[f],v[f]
            for (x,_,a),h in zip(q,v):
                cle=(int((K.A_AVANT-a)//1),int(c*x/.5)); 
                if cle not in G or G[cle][0]>h: G[cle]=(h,nom)
        if not G: continue
        h,nom=min(G.values()); print("PLACE sortie %.2f porte %s : minimum %.2f (%s)"%(s,n,h,nom))
        if s==0 or h<.9:
            bs=sorted({k[0] for k in G}); 
            for b in bs: print("PLACE   b %2d : "%b+" ".join("%5s"%("%.2f"%G[(b,i)][0] if (b,i) in G else ".") for i in range(0,13)))
            print("PLACE   pieces sous 1.0 :",sorted({v[1] for v in G.values() if v[0]<1.0}))
