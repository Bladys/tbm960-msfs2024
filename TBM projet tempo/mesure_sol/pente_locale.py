# -*- coding: utf-8 -*-
"""Pentes locales du sol le long de l'avion, et ce que donnerait un plan unique sous la roue principale droite (non visible)."""
import sys; sys.path.insert(0,'mesure_sol')
import numpy as np
from mesures import SOL
pr=np.load('mesure_sol/p2_princ.npy'); c3=np.load('mesure_sol/p3_coupe.npy'); c2=np.load('mesure_sol/p2_coupe.npy'); R=np.load('mesure_sol/p1_coupe.npy',allow_pickle=True).item()
def pente(a,y): k,C=np.polyfit(a,y,1,cov=True); return k[0],np.sqrt(C[0,0])
print('pente dy/da : prevue -0.0053'); 
for n,a,y in [('roue principale gauche (p2)',pr[:,4],pr[:,3]),('cale arriere du nez (p3)',c3[:,4],c3[:,3]),('p2 AV_G',c2[c2[:,0]==0][:,5],c2[c2[:,0]==0][:,4]),('p2 AR_G',c2[c2[:,0]==1][:,5],c2[c2[:,0]==1][:,4])]+[('p1 '+k,v[:,4],v[:,3]) for k,v in R.items() if 'flanc' in k]:
    p,s=pente(a,y); print('   %-32s %+.4f +- %.4f  (a de %.1f a %.1f)'%(n,p,s,a.min(),a.max()))
# plan unique cale sur les points visibles -> hauteur sous la roue principale droite
G=[(6.27,-49.63,-54.501),(79.13,-159.74,-53.487),(171.21,-31.82,-50.380),(171.94,-85.28,-50.778),(128.71,-30.47,-51.365),(128.11,-83.94,-52.012),(145.2,-6.1,-50.866),(99.62,-52.49,-52.264),(90.31,-67.59,-53.027),(80.98,-73.61,-53.483)]
G=np.array(G); c=np.linalg.lstsq(np.c_[np.ones(len(G)),G[:,0],G[:,1]],G[:,2],rcond=None)[0]; e=G[:,2]-np.c_[np.ones(len(G)),G[:,0],G[:,1]]@c
f=lambda x,a:c[0]+c[1]*x+c[2]*a
print('plan unique : pente laterale %.4f, longitudinale %.4f, residus'%(c[1],c[2]),np.round(e,2)); yd=f(-76.26,-161.08); yg=f(76.26,-161.08)
print('   sol sous la roue principale gauche %.2f (contact mesure -53.66), sous la droite %.2f : %.2f in plus bas'%(yg,yd,yg-yd))
# compression correspondante : y essieu(t) = -51.087 + 3.9 t ; rayon charge 7.50
comp=lambda y:(y+7.50+51.087); print('   enfoncement de la jambe gauche mesure %.2f in ; droite sous ce plan unique %.2f in ; charge droite/gauche = %.2f si la jambe est lineaire'%(comp(-53.66),comp(-53.66-(yg-yd)),comp(-53.66-(yg-yd))/comp(-53.66)))
r=comp(-53.66-(yg-yd))/comp(-53.66); print('   le centre de gravite devrait etre a %.0f in a gauche de l axe'%(76.26*(1-r)/(1+r)*.86))
