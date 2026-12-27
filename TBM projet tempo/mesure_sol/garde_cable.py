# -*- coding: utf-8 -*-
"""Hauteur du sol vu (au-dessus de Y_SOL) le long du trajet d'un cable suspendu, par une surface lisse (plaque mince) passant pres de tous les points mesures. Le trajet est celui des points de depart de essai_2312/cable/suspendu.py (lu seulement)."""
import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, json
from mesures import SOL
S=json.load(open('mesure_sol/sol_mesure.json',encoding='utf-8')); P=np.array([(p['x'],p['a'],p['ecart_po']) for p in S['points']])
P=np.vstack([P,[(6.,-46.2,-.47),(76.3,-161.1,-.09),(-76.3,-161.1,-.09)]])   # sous les roues de l'avion ; roue droite : deduite de l'equilibre, non vue
def plaque(P,lis):
    X=P[:,:2]/100; U=lambda r:np.where(r>0,r*r*np.log(np.maximum(r,1e-9)),0); d=np.linalg.norm(X[:,None]-X[None],axis=2); n=len(X); A=np.block([[U(d)+lis*np.eye(n),np.c_[np.ones(n),X]],[np.c_[np.ones(n),X].T,np.zeros((3,3))]]); k=np.linalg.solve(A,np.r_[P[:,2],np.zeros(3)]); return lambda x,a:(U(np.linalg.norm(np.array([x,a])/100-X,axis=1))@k[:n]+k[n]+k[n+1]*x/100+k[n+2]*a/100)
f=plaque(P,1e-3); r=np.array([f(x,a)-e for x,a,e in P]); print('surface : ecart aux %d points, eqm %.3f in, max %.3f'%(len(P),np.sqrt((r**2).mean()),np.abs(r).max()))
# validation : on retire un point a la fois
v=[plaque(np.delete(P,i,0),1e-3)(P[i,0],P[i,1])-P[i,2] for i in range(len(P)-3)]; print('point retire puis predit : eqm %.2f in, max %.2f in'%(np.sqrt(np.mean(np.square(v))),np.abs(v).max()))
O=np.array([150.,-54.146,-19.]); T=np.array([(-4,14,13),(-14,9,17),(-24,8,15),(-34,7,12),(-50,6.4,2),(-66,6,-10),(-80,7,-21),(-96,9,-32),(-116,16,-44)],float)+O
c=S['plan_chariot']; pl=lambda x,a:c['y0']+c['par_x']*(x-150)+c['par_a']*(a+58.4)-SOL(a)
for x,y,a in T: print('   x %.0f a %.0f : sol vu %+.1f in au-dessus de Y_SOL (plan du chariot prolonge %+.1f)'%(x,a,f(x,a),pl(x,a)))
