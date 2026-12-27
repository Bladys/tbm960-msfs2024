import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from avion import avion
from gltf_np import Modele
W,H=1085,1082; J=vue.lit('essai_2312/p3_cale.png'); p=np.load('mesure_sol/p3_cam1.npy'); t=float(np.load('mesure_sol/p3_t.npy'))
D=avion(vue.Decor(taille=1024),train=t,chariot=False,moteur=False,cales=True,helice=False,ailes=False,principal=False,fuselage=False); V=Vue(D,p,W,H,J)
P=D.points(V.X,V.q); nm=D.noms(V.X); nomp=[z[3] for z in D.T]; cal=np.array(['CALES' in n for n in nomp]); m=(nm>=0)&cal[np.maximum(nm,0)]; c=m&(P[...,0]>6.8)
def bas(x,a): return -54.50+(x-6.26)*k1+(a+49.92)*.0095
# bord exterieur de la corde : pour chaque direction depuis le centre de l'anneau (590,700) chercher le pixel de corde le plus eloigne
cx,cy=590.,700.; out=[]
for an in np.arange(-40,221,4.):
    d=np.array([np.cos(np.radians(an)),np.sin(np.radians(an))]); r=np.arange(60,420,.5); u=(cx+d[0]*r).astype(int); v=(cy+d[1]*r).astype(int); ok=(u>=0)&(u<W)&(v>=0)&(v<H); s=np.zeros(len(r),bool); s[ok]=c[v[ok],u[ok]]
    if not s.any(): continue
    i=np.where(s)[0].max(); q=P[v[i],u[i]]; x,y,f,z=V.bord(cx+d[0]*(r[i]+.5),cy+d[1]*(r[i]+.5),d,demi=6,larg=1.0,sig=.6); out.append((an,cx+d[0]*r[i],cy+d[1]*r[i],z,f,*q))
print('angle   pixel du bord du rendu   ecart du bord vu (px, vers l exterieur)  force   point 3D du bord   sol local si pente laterale 0 / 0.0136 / 0.025')
for l in out:
    x,yy,a=l[5:8]; h=[]
    for k1 in (0,.0136,.025): h.append(yy-bas(x,a))
    print('%5.0f  (%.0f, %.0f)  %+5.2f  %.3f  (%.2f, %.3f, %.2f)  hauteur au dessus du sol %+.2f %+.2f %+.2f'%(l[0],l[1],l[2],l[3],l[4],x,yy,a,*h))
