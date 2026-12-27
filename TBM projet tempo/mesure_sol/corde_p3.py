import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from avion import avion
from PIL import Image, ImageDraw
W,H=1085,1082; J=vue.lit('essai_2312/p3_cale.png'); p=np.load('mesure_sol/p3_cam1.npy'); t=float(np.load('mesure_sol/p3_t.npy'))
D=avion(vue.Decor(taille=1024),train=t,chariot=False,moteur=False,cales=True,helice=False,ailes=False,principal=False,fuselage=False); V=Vue(D,p,W,H,J)
P=D.points(V.X,V.q); nm=D.noms(V.X); nomp=[z[3] for z in D.T]; mats=[z[4] for z in D.T]; cal=np.array(['CALES' in n for n in nomp]); m=(nm>=0)&cal[np.maximum(nm,0)]
print('materiaux des cales',sorted(set((n,k) for n,k in zip(nomp,mats) if 'CALES' in n)))
# corde : x > 6.5 pouces
c=m&(P[...,0]>6.6); ys,xs=np.where(c); print('corde pixels',c.sum(),'x %.1f..%.1f a %.1f..%.1f y %.2f..%.2f'%(P[c][:,0].min(),P[c][:,0].max(),P[c][:,2].min(),P[c][:,2].max(),P[c][:,1].min(),P[c][:,1].max()))
# hauteur des points visibles du bord exterieur (cote camera) de la corde, par rapport a un sol plat a -54.5 et incline
from scipy import ndimage as nd
