# -*- coding: utf-8 -*-
"""main courante : geometrie qui respecte a la fois N2PD (sortie), les 960 (bout du tube) et l'image 11:40 (rangee)"""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np
from scipy.optimize import least_squares
R=lambda t:np.array([[np.cos(np.radians(t)),-np.sin(np.radians(t))],[np.sin(np.radians(t)),np.cos(np.radians(t))]])
RAC,BOUT=np.array([25.86,8.69]),np.array([41.40,-2.62]); T=(BOUT-RAC)/np.hypot(*(BOUT-RAC))
def inter(A,ra,B,rb,s):
    d=B-A; D=np.hypot(*d); x=(ra*ra+D*D-rb*rb)/(2*D); h2=ra*ra-x*x; u=d/D; return A+u*x+s*np.array([-u[1],u[0]])*np.sqrt(max(h2,0)),h2
def geo(q):
    P,s,I,K,b=q[:2],q[2],q[3:5],q[5:7],q[7]; S=RAC+s*T; return P,S,I,K,b
def range_(q,s=None):
    P,S,I,K,b=geo(q); S2=P+R(-b)@(S-P); L1=np.hypot(*(K-S)); L=np.hypot(*(I-K)); c=[inter(S2,L1,I,L,k) for k in (1,-1)]; k=min(c,key=lambda z:z[0][0]); return S2,k[0],k[1],L1,L,P+R(-b)@(BOUT-P),P+R(-b)@(RAC-P)
def res(q):
    P,S,I,K,b=geo(q); S2,K2,h,L1,L,B2,A2=range_(q); t=(B2-A2)/np.hypot(*(B2-A2)); xt=A2[0]+t[0]*(I[1]-A2[1])/t[1]       # x de l'axe du tube a la hauteur de I
    n=np.array([-(I-S)[1],(I-S)[0]]); n/=np.hypot(*n); n=n if n[1]<0 else -n; sag=(K-S)@n
    d=K2-I; return np.r_[(P-(22.22,9.12))/.12,(S-(30.8,5.15))/.35,(I-(22.2,-1.0))/.35,(K-(27.1,2.4))/.35,(sag-0.0)/.004,(xt-I[0]-1.1)/.25,(d-(-2.2,5.8))/.5,(b-60)/3,min(h,0)*3,(S2[1]-I[1]-1.5)/.4]
if __name__=="__main__":
    best=None
    for b in (56,60,64,68):
        for ix in (21.8,22.4):
            r=least_squares(res,[22.3,9.1,6.0,ix,-1.0,27.1,2.4,b]); 
            if best is None or r.cost<best.cost: best=r
    q=best.x; P,S,I,K,b=geo(q); S2,K2,h,L1,L,B2,A2=range_(q); print("cout %.2f"%best.cost,"P",np.round(P,2),"S",np.round(S,2),"K",np.round(K,2),"I",np.round(I,2),"course %.1f"%b,"L1 %.2f L %.2f"%(L1,L)); print("range : S'",np.round(S2,2),"K'",np.round(K2,2),"h2 %.2f"%h,"racine",np.round(A2,2),"bout",np.round(B2,2)); print(np.round(res(q),2))
    for c in np.linspace(0,1,11):
        X=q.copy(); X[7]=b*(1-c); S2,k,h,*_=range_(X); P,S0,I,K0,_=geo(q); S2=P+R(-X[7])@(S-P); a,b_=inter(S2,L1,I,L,1),inter(S2,L1,I,L,-1); print("c%.1f S(%.2f;%.2f) D %.2f/%.2f h2 %.2f  +(%.2f;%.2f) -(%.2f;%.2f)"%(c,*S2,np.hypot(*(S2-I)),L-L1,a[1],*a[0],*b_[0]))
    np.save("rampe6.npy",q)
