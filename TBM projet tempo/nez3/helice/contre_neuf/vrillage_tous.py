# -*- coding: utf-8 -*-
"""pour chaque photo : vrillage supplementaire (deg) qui explique la largeur apparente de la pale a chaque rayon (corde et epaisseur du modele gardees)"""
from bf_auto import *
from bf_auto import corde
import io,contextlib
def pt(face,r,s):
    ex,inn=K.section(r,60); L=ex if face=='av' else inn; a=ex[0]; f=(ex[-1]+inn[-1])/2; c=np.hypot(*(f-a)); u=(f-a)/c; q=(L-a)@u; o=np.argsort(q)
    P=a+s*u if s<0 else (f+(s-c)*u if s>c else np.array([np.interp(s,q[o],L[o,0]),np.interp(s,q[o],L[o,1])])); return np.array([*P,r])
def larg(C,p,num,r,d,kt=1.):
    ex,inn=K.section(r,60); Q=np.vstack([ex,inn]); a=ex[0]; f=(ex[-1]+inn[-1])/2; u=(f-a)/np.hypot(*(f-a)); n=np.array([-u[1],u[0]]); x=Q@u; y=(Q@n)*kt; P=x[:,None]*u+y[:,None]*n
    an=np.radians(d); ca,sa=np.cos(an),np.sin(an); P=np.stack([P[:,0]*ca-P[:,1]*sa,P[:,0]*sa+P[:,1]*ca],1); q=proj(C,pale(p[0]+72*num,p[1],np.c_[P,np.full(len(P),r)]))
    e=proj(C,pale(p[0]+72*num,p[1],np.array([pt('av',r,0.),pt('av',r,5.)]))); w=(e[1]-e[0])/np.linalg.norm(e[1]-e[0]); h=q@w; return h.min(),h.max(),w,np.linalg.norm(e[1]-e[0])/5
SEL=[("n330kt",0,'av'),("fhahf554",0,'av'),("n960dh",0,'av'),("n330kt",3,'ar'),("n960dh",3,'ar'),("n961pg",0,'ar')]
def ligne(k,num,face):
    C=cam_hel(k); p=POSE[k]; t=releve(k,num,face); out={}
    for r in np.arange(26,10.4,-1.):
        c=corde(r); eB,gB,eA,gA=t[r]
        q=proj(C,pale(p[0]+72*num,p[1],np.array([pt(face,r,eA),pt(face,r,c+eB)]))); a0,b0,w,ppi=larg(C,p,num,r,0.); Wo=abs((q[1]-q[0])@w); Wm=b0-a0
        ds=np.arange(-20,31,1.); W=np.array([np.subtract(*larg(C,p,num,r,d)[1::-1]) for d in ds]); s=(W[ds==1][0]-W[ds==-1][0])/2/ppi
        z=np.interp(0,(W-Wo)[::int(np.sign(s)) or 1],ds[::int(np.sign(s)) or 1]) if (W-Wo).min()<0<(W-Wo).max() else np.nan
        out[r]=((Wo-Wm)/ppi,z,s,gB,gA)
    return out
if __name__=="__main__":
    T=[ligne(*l) for l in SEL]
    print("largeur photo - modele (po) / vrillage a ajouter (deg) / sensibilite (po par deg)")
    print("R    "+"".join("%-26s"%("%s %d%s"%l) for l in SEL))
    for r in np.arange(26,10.4,-1.): print("%4.0f "%r+"".join("%+5.2f %+6.1f %+6.3f [%2.0f]    "%(t[r][0],t[r][1],t[r][2],t[r][3]) for t in T))
