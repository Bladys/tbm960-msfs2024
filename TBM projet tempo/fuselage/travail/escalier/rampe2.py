# -*- coding: utf-8 -*-
"""main courante : compromis entre les mesures (deploye) et le repli (biellette S-K, barre K-I pivotant a son bout interieur, genou vers le haut : image 11:40)"""
import numpy as np
from scipy.optimize import least_squares
def R(t): c,s=np.cos(np.radians(t)),np.sin(np.radians(t)); return np.array([[c,-s],[s,c]])
def genou(S,I,L1,L2,s=1):
    d=I-S; D=np.hypot(*d); x=(L1*L1+D*D-L2*L2)/(2*D); h2=L1*L1-x*x; u=d/D; n=np.array([-u[1],u[0]]); return S+u*x+n*np.sqrt(max(h2,0))*s, h2
def res(q,out=False):
    P,Rc,S,I=q[0:2],q[2:4],q[4:6],q[6:8]; th=q[8]; L1=q[9]
    D=np.hypot(*(I-S)); L2=D-L1+.004; K=S+(I-S)*L1/D; S2=P+R(-th)@(S-P); d2=np.hypot(*(S2-I)); 
    B=np.array([41.4,-2.6]); B2=P+R(-th)@(B-P)
    e=[(P[0]-22.2)/.4,(P[1]-9.05)/.2,(S[0]-30.55)/.35,(S[1]-5.25)/.2,(K[0]-26.95)/.35,(K[1]-2.25)/.18,(I[0]-21.5)/.6,(I[1]+1.0)/.3,(th-70)/4, max(0,(abs(L2-L1)+.12-d2))/.02, max(0,16.9-B2[0])/.1, max(0,-12.9-B2[1])/.05,(L1/L2-.735)/.03]
    # S sur le tube
    u=(B-Rc)/np.hypot(*(B-Rc)); e+=[((S-Rc)@np.array([-u[1],u[0]]))/.08,(Rc[0]-25.95)/.25,(Rc[1]-8.72)/.12]
    if out: K2,h=genou(S2,I,L1,L2,1); K3,_=genou(S2,I,L1,L2,-1); print("P",np.round(P,2),"racine",np.round(Rc,2),"S",np.round(S,2),"K",np.round(K,2),"I",np.round(I,2),"th %.1f L1 %.2f L2 %.2f"%(th,L1,L2)); print("range S'",np.round(S2,2),"d",round(d2,2),"K'",np.round(K2,2),np.round(K3,2),"bout",np.round(B2,2),"racine",np.round(P+R(-th)@(Rc-P),2))
    return np.array(e)
for th0 in (66,70,75):
    r=least_squares(res,[22.2,9.05,25.95,8.72,30.55,5.25,21.5,-1.0,th0,4.6]); print("cout",round(r.cost,2)); res(r.x,True)
