# -*- coding: utf-8 -*-
"""Ecart de la section actuelle du module aux lignes des photos, sous la camera fine et sous la camera de l'ajustement commun."""
from m_tout import *
import importlib.util, types
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/"
s=open(S+"pieces_train_trappes.py",encoding="utf-8").read(); i,j=s.index("def profil_porte(c, a):"),s.index("def porte(c):"); k=s.index("CREUX_PHARE = "); ns=dict(np=np,K=K,PLI=K.A_JOINT_PORTE if hasattr(K,"A_JOINT_PORTE") else -80.7); exec(s[k:s.index("\n",k)],ns); exec(s[i:j],ns); pp=ns["profil_porte"]
q=np.array(json.load(open("m_tout.json"))); xj,yj,_=modele(q,{})
def lignes(c,x,d):
    P=lambda u,v,b: np.array([pjc(pt3(c,uu,vv,bb,x[7] if c>0 else x[8]),x)[0] for uu,vv,bb in zip(*(t.ravel() for t in np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float),np.asarray(b,float)))) ])+d
    U=np.linspace(1.7,4.6,4); B=np.array(([1.87,7.35,11.45,15.15,17.55] if c>0 else [1.87,5.95,11.95])+[21.39,22.05,26.75,33.35,35.6]); pr=[pp(c,-45.05-b) for b in B]; B2=np.r_[1.2,B[1:]]; pr2=[pp(c,-45.05-b) for b in B2]
    return dict(avant=P(U,.085,0*U),crete=P(U,.72,0*U+1.86),arete=P([xc(b)-t[5] for b,t in zip(B,pr)],[t[2] for t in pr],B),pied=P([xc(b)-t[4] for b,t in zip(B2,pr2)],.13,B2),pieda=P(U,.13,0*U+1.15),haut=P([t[1] for b,t in zip(B,pr) if not 21.5<b<27.5],[t[2] for b,t in zip(B,pr) if not 21.5<b<27.5],[b for b in B if not 21.5<b<27.5]))
if __name__=="__main__":
    for nom,x,dec in (("camera fine",xr,{1:np.zeros(2),-1:np.zeros(2)}),("ajustement commun",xj,{1:np.array([yj["dxL"],yj["dyL"]]),-1:np.array([yj["dxR"],yj["dyR"]])})):
        print("==",nom)
        for c,D_ in ((1,L),(-1,R_)):
            l=lignes(c,x,dec[c]); print("  porte","gauche" if c>0 else "droite"," ".join("%s %s"%(k,np.round(dist(D_[k],l[k])).astype(int)) for k in D_ if k in l))
