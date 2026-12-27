# -*- coding: utf-8 -*-
"""Corrections chiffrees : cales avant, chariot, cable, marge. Verifiees sur les sommets des maillages."""
import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, json, vue
from mesures import SOL
from avion import noeud, trs
t=float(np.load('mesure_sol/p3_t.npy')); T={'TRAIN_AVANT':t}
# --- sol vu, autour de la roue avant : droite ajustee sur la coupe de la cale arriere
c3=np.load('mesure_sol/p3_coupe.npy'); k=np.polyfit(c3[:,4],c3[:,3],1); solnez=lambda a:np.polyval(k,a)
print('instant TRAIN_AVANT mesure %.3f s ; sol vu sous la cale arriere : %.3f in a a=%.1f, pente %+.4f ; prolonge sous l essieu (a -46.22) %.3f'%(t,np.median(c3[:,3]),np.median(c3[:,4]),k[0],solnez(-46.22)))
K=noeud('TBM960_TRAIN','TRAIN_COULISSANT',T); anc=K@trs((0,-.3820,.0648)); neuf=noeud('TBM960_TRAIN','CALES_POINT',T)
for nom,M in (('accrochage 0.5.0',anc),('noeud CALES_POINT (projet actuel)',neuf)):
    print(nom,': origine y %.3f a %.3f, tangage %.2f deg'%(M[1,3]/.0254,M[2,3]/.0254,np.degrees(np.arctan2(M[1,2],M[2,2]))))
    for b,a in (('pied avant de la cale avant',10.47),('pied arriere de la cale avant',4.69),('pied avant de la cale arriere',-4.63),('pied arriere de la cale arriere',-10.53)):
        q=(M@np.array([0,0,a*.0254,1]))[:3]/.0254; print('     %-32s a %.2f, y %.3f ; au-dessus du sol vu de %+.2f in (%+.0f mm)'%(b,q[2],q[1],q[1]-solnez(q[2]),25.4*(q[1]-solnez(q[2]))))
for d in (.005,.008): 
    dl=K[:3,:3].T@np.array([0,-d,0]); L=np.linalg.inv(K)@neuf; print('   CALES_POINT abaisse de %.0f mm (vertical) : translation'%(d*1000),np.round(L[:3,3]+dl,6),'au lieu de',np.round(L[:3,3],6))
# --- plan du sol sous le chariot, pose a donner
S=json.load(open('mesure_sol/sol_mesure.json',encoding='utf-8')); c=S['plan_chariot']; P=lambda x,a:c['y0']+c['par_x']*(x-150)+c['par_a']*(a+58.4)
G={'GPU_APPROCHE':0,'GPU_CABLE':99}; D=vue.Decor(taille=128); D.ajoute('TBM960_GROUPE_PARC',0,G,seulement=('CHARIOT','CABLE','CABLE_FIXE','CHAINE_CABLE','FICHE')); 
nom=[z[3] for z in D.T]; V={}
for i,n in enumerate(nom): V.setdefault(n,[]).append(np.asarray(D.P[i]).reshape(-1,3)/.0254)
V={n:np.unique(np.concatenate(v).round(4),axis=0) for n,v in V.items()}; print(sorted(V))
H=P(150,-58.4)-SOL(-58.4); ro=np.arctan(c['par_x']); ta=np.arctan(c['par_a'])-np.arctan(-.005345); print('chariot : +%.2f in (%.0f mm), roulis %.2f deg, tangage %.2f deg, autour du point de sol (150, %.2f, -58.4)'%(H,25.4*H,np.degrees(ro),np.degrees(ta),SOL(-58.4)))
def pose(X):  # deplacement rigide : incline autour du point de sol au centre des roues puis monte
    o=np.array([150.,SOL(-58.4),-58.4]); cx,sx=np.cos(ta),np.sin(ta); cz,sz=np.cos(ro),np.sin(ro); Rx=np.array([[1,0,0],[0,cx,sx],[0,-sx,cx]]); Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); return (X-o)@(Rz@Rx).T+o+np.array([0,H,0])
for r in ('ROUE_AV_G','ROUE_AR_G','ROUE_AV_D','ROUE_AR_D'):
    X=V[r+'_MESH']; b=X[X[:,1]<X[:,1].min()+.05]; m=b.mean(0); q=pose(b).mean(0); 
    av=(X[:,1]-P(X[:,0],X[:,2])).min(); Y=pose(X); ap=(Y[:,1]-P(Y[:,0],Y[:,2])).min(); w=(X[:,1]-SOL(X[:,2])).min()
    print('   %s bas du pneu (%.1f, %.2f, %.1f) ; bas du pneu / sol : prevu %+.2f, dans le jeu %+.2f in (%+.0f mm), apres correction %+.2f in'%(r,*m,w,av,25.4*av,ap))
# --- cable
for n in ('CABLE_FIXE_MESH','CHAINE_CABLE_MESH'):
    if n in V: X=V[n]; print(n,'x %.1f a %.1f ; a %.1f a %.1f ; y %.2f a %.2f'%(X[:,0].min(),X[:,0].max(),X[:,2].min(),X[:,2].max(),X[:,1].min(),X[:,1].max()))
Q=np.array([(p['x'],p['a'],p['y_sol']) for p in S['points'] if 'cable' in p['point']]); X=V['CABLE_FIXE_MESH']; 
bas=X[X[:,1]<-52.2]; print('   dessus du cable pose, median du bas : y %.2f, soit %+.2f in au-dessus de Y_SOL'%(np.median(bas[:,1]),np.median(bas[:,1]-SOL(bas[:,2]))))
print('   relevement necessaire le long du cable :'); q=Q[np.argsort(Q[:,0])]
for x,a,y in q: print('      x %.1f a %.1f : %+.2f in (%+.0f mm)'%(x,a,y-SOL(a),25.4*(y-SOL(a))))
s=Q[:,0]>83; A=np.c_[np.ones(s.sum()),Q[s,0]-84,Q[s,1]+76]; z=Q[s,2]-SOL(Q[s,1]); k2=np.linalg.lstsq(A,z,rcond=None)[0]; print('   cable fixe bascule d un bloc : %.2f in a la jonction (84, -76), %+.4f par pouce vers la gauche (%.2f deg), %+.4f par pouce vers l avant (%.2f deg) ; ecart restant max %.2f in, eqm %.2f'%(k2[0],k2[1],np.degrees(np.arctan(k2[1])),k2[2],np.degrees(np.arctan(k2[2])),np.abs(z-A@k2).max(),np.sqrt(((z-A@k2)**2).mean())))
A1=np.c_[Q[s,0]-84]; z1=z-.53; k3=np.linalg.lstsq(A1,z1,rcond=None)[0]; print('   variante a une seule bascule laterale depuis +0.53 in : %.2f deg, ecart restant max %.2f in'%(np.degrees(np.arctan(k3[0])),np.abs(z1-A1@k3).max()))
print('   maillons :'); 
for i in range(20):
    J=noeud('TBM960_GROUPE_PARC','CABLE_%02d'%i,G)[:3,3]/.0254; print('      CABLE_%02d x %.1f y %.2f a %.1f'%(i,*J),end=' ;' if i%3!=2 else '\n')
print('\nmarge : 1 %% de cassure de pente a partir de x = 76 donne au centre du chariot %.2f in, aux roues exterieures %.2f in, au cable a x = 100 %.2f in'%(.01*(150-76),.01*(171.5-76),.01*(100-76)))
