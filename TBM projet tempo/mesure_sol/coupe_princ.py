import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from avion import avion
W,H=1364,866; J=vue.lit('essai_2312/p2_groupe.png'); p=np.load('mesure_sol/p2_cam3.npy'); ag=float(np.load('mesure_sol/p1_amort_g.npy')); t=float(np.load('mesure_sol/p3_t.npy'))
D=avion(vue.Decor(taille=1024),train=t,amort_g=ag,amort_d=ag,cales=True,moteur=False,helice=False,fuselage=False,ailes=False,chariot=False); V=Vue(D,p,W,H,J)
nomp=[z[3] for z in D.T]; print(sorted(set(nomp)))
res=[]
for u in np.arange(1318,1363,1.5):
    x,y,f,z=V.bord(u,446.0,np.array([0.,1.]),demi=3,larg=1.5,sig=.5); Q,n=V.point(x,y-.4)
    if Q is None: continue
    res.append((x,y,*Q,f)); print('%.1f %.2f'%(x,y),n,np.round(Q,3),'force %.3f'%f)
res=np.array(res); np.save('mesure_sol/p2_princ.npy',res); y=res[:,3]
print('roue principale gauche : sol vu y median %.3f ecart type %.3f  x %.2f a %.2f..%.2f ; prevu %.3f ; contact calcule avec la compression %.3f'%(np.median(y),y.std(),res[:,2].mean(),res[:,4].min(),res[:,4].max(),SOL(res[:,4].mean()),-46.164-7.5))
