# -*- coding: utf-8 -*-
"""par rayon : angle, corde et epaisseur du pied qui expliquent les 4 bords vus sur N330KT (pale 0 face avant, pale 3 face arriere)"""
from bande_ba import *
from scipy.optimize import least_squares
# bords releves sur les deroules (s en pouces du modele) : R: (BA, BF)
AV={20:(.1,9.3),19:(.1,9.05),18:(.1,8.75),17:(.1,8.4),16:(.1,8.15),15:(.1,7.75),14:(.1,7.25),13:(.1,6.6),12:(.1,5.55),11.5:(.1,4.9),11:(.1,4.4)}
AR={19:(0.05,9.2),18:(0.0,8.95),17:(-.02,8.6),16:(-.05,8.4),15:(-.05,8.0),14:(-.08,7.55),13:(-.1,7.1),12:(-.13,6.45),11.5:(-.15,5.9),11:(-.15,5.45),10.5:(-.15,4.95),10:(-.18,4.45)}
def pt_deroule(face,r,s):
    ex,inn=K.section(r,60); L=ex if face=='av' else inn; a=ex[0]; f=(ex[-1]+inn[-1])/2; c=np.hypot(*(f-a)); u=(f-a)/c; q=(L-a)@u; o=np.argsort(q)
    if s<0: P=a+s*u
    elif s>c: P=f+(s-c)*u
    else: P=np.array([np.interp(s,q[o],L[o,0]),np.interp(s,q[o],L[o,1])])
    return np.array([*P,r])
C=cam_hel("n330kt"); p=POSE["n330kt"]
def px(num,X,b): return proj(C,pale(p[0]+72*num,b,X))
def sect(r,d,kc,kt,dx,dy):
    ex,inn=K.section(r,60); Q=np.vstack([ex,inn]); a=ex[0]; f=(ex[-1]+inn[-1])/2; c=np.hypot(*(f-a)); u=(f-a)/c; n=np.array([-u[1],u[0]]); m=a+.0*u
    # repere corde, origine = axe de calage (0,0)
    x=Q@u; y=Q@n; x=x*kc; y=y*kt; P=x[:,None]*u+y[:,None]*n; an=np.radians(d); ca,sa=np.cos(an),np.sin(an); P=np.stack([P[:,0]*ca-P[:,1]*sa,P[:,0]*sa+P[:,1]*ca],1)+[dx,dy]; return np.c_[P,np.full(len(P),r)]
def bords(num,r,par,b):
    d,kc,kt,dx,dy=par; q=px(num,sect(r,d,kc,kt,dx,dy),b); e=px(num,np.array([pt_deroule('av',r,0.),pt_deroule('av',r,5.)]),b); u=(e[1]-e[0])/np.linalg.norm(e[1]-e[0]); h=q@u; return h.min(),h.max(),u
def obs(num,face,r,S,b):
    e=px(num,np.array([pt_deroule('av',r,0.),pt_deroule('av',r,5.)]),b); u=(e[1]-e[0])/np.linalg.norm(e[1]-e[0]); q=px(num,np.array([pt_deroule(face,r,S[0]),pt_deroule(face,r,S[1])]),b); return q@u
if __name__=="__main__":
    b=p[1]; kpx=24.0
    print("R   | modele: ecart BA,BF av ; BA,BF ar (po) | d(deg) kc  | avec kt libre")
    for r in (19,18,17,16,15,14,13,12,11.5,11):
        oa=obs(0,'av',r,AV[r],b); or_=obs(3,'ar',r,AR[r],b)
        def f(par):
            a=bords(0,r,par,b)[:2]; c=bords(3,r,par,b)[:2]; return np.r_[np.sort(a)-np.sort(oa),np.sort(c)-np.sort(or_)]/kpx
        e0=f((0,1,1,0,0)); 
        g=least_squares(lambda v: np.r_[f((v[0],v[1],1,v[2],v[3])),(v[1]-1)/2,v[2]/3,v[3]/3],[0,1,0,0]); 
        g2=least_squares(lambda v: np.r_[f((v[0],v[1],v[2],v[3],v[4])),(v[1]-1)/2,(v[2]-1)/2,v[3]/3,v[4]/3],[0,1,1,0,0])
        print(r,np.round(e0,2),"|",np.round(g.x,2),"res",np.round(np.abs(g.fun[:4]).max(),2),"|",np.round(g2.x,2),np.round(np.abs(g2.fun[:4]).max(),2))
