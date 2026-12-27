# -*- coding: utf-8 -*-
"""pixel de la photo (repere helice) -> rayon, fraction de corde, pouces depuis le bord d'attaque, sur la pale k du modele"""
from profil import *
def cadre15(k,n=1500,demi=50):
    C=cam_hel(k); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n); V["f"]=n/2/(demi/d); return C,V
def cadre30(k,n=3000):
    C=cam_hel(k); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); return C,vcam(az,el,r,(0,0,0),n,n)
_T=LOC[PF]
def touche(V,k,pale_k,uv,b=86.1):
    """premier point de la pale touche par le rayon du pixel uv"""
    X=pale(POSE[k][0]+72*pale_k,b); T=X[PF]; o=V["o"]; q=np.array([(uv[0]-V["W"]/2)/V["f"],-(uv[1]-V["H"]/2)/V["f"],-1.0]); d=q@V["B"]
    e1=T[:,1]-T[:,0]; e2=T[:,2]-T[:,0]; h=np.cross(d,e2); a=(e1*h).sum(1); a=np.where(np.abs(a)<1e-12,1e-12,a); s=o-T[:,0]; u=(s*h).sum(1)/a; Q=np.cross(s,e1); v=(Q*d).sum(1)/a; t=(Q*e2).sum(1)/a
    ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>0)
    if not ok.any(): return None
    i=np.where(ok)[0][t[ok].argmin()]; w=np.array([1-u[i]-v[i],u[i],v[i]]); return w@_T[i]
def sur(V,k,pale_k,uv,b=86.1):
    P=touche(V,k,pale_k,uv,b)
    if P is None: return None
    r=P[2]; ex,inn=K.section(r,16); le=ex[0]; te=(ex[-1]+inn[-1])/2; c=te-le; f=((P[:2]-le)@c)/(c@c); L=np.hypot(*c); return round(float(r),2),round(float(f),3),round(float(f*L),2),round(float(L),2)
