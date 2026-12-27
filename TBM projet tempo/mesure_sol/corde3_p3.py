import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from avion import avion
W,H=1085,1082; J=vue.lit('essai_2312/p3_cale.png'); p=np.load('mesure_sol/p3_cam1.npy'); t=float(np.load('mesure_sol/p3_t.npy'))
D=avion(vue.Decor(taille=2048),train=t,chariot=False,moteur=False,cales=True,helice=False,ailes=False,principal=False,fuselage=False); I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33))
nm=D.noms(X); nomp=[z[3] for z in D.T]; cal=np.array(['CALES' in n for n in nomp]); m=(nm>=0)&cal[np.maximum(nm,0)]; c=m&(P[...,0]>6.8)&(P[...,2]<-44)
jaune=lambda I:(np.minimum(I[...,0],I[...,1])-I[...,2]); JI,JJ=jaune(I),jaune(J); print('jaune rendu',np.percentile(JI[c],[10,50,90]).round(2),'capture',np.percentile(JJ[c],[10,50,90]).round(2),'sol capture',np.percentile(JJ[780:900,850:960],[1,50,99]).round(2))
# bords exterieurs (vers la droite / le bas) des brins jaunes : dernier pixel jaune du rendu sur chaque ligne, puis meme mesure (sous-pixel) sur la capture
from numpy import interp
rows=[]
for v in range(745,905):
    xs=np.where(c[v])[0]
    if not len(xs): continue
    u=xs.max()
    if JI[v,max(0,u-2)]<.25: continue      # brin noir
    s=.5*np.median(JJ[v,u-7:u-2]); 
    if np.median(JJ[v,u-7:u-2])<.08: continue
    l=JJ[v,u-6:u+8]; k=np.where((l[:-1]>=s)&(l[1:]<s))[0]
    if not len(k): continue
    k=k[0]; b=u-6+k+.5+(l[k]-s)/(l[k]-l[k+1])
    q3=P[v,u]; rows.append((v,u+1,b,b-(u+1),*q3))
r=np.array(rows); print(len(r)); 
for l in r[::4]: print('ligne %d bord rendu %d vu %.2f ecart %+.2f px  point (%.2f, %.3f, %.2f)'%tuple(l))
bas=r[r[:,5]<np.percentile(r[:,5],20)]; print('points les plus bas de la corde encore visibles : y %.3f..%.3f a x %.1f..%.1f a %.1f..%.1f ; ecart de bord moyen %.2f px (ecart type %.2f) ; ailleurs %.2f px'%(bas[:,5].min(),bas[:,5].max(),bas[:,4].min(),bas[:,4].max(),bas[:,6].min(),bas[:,6].max(),bas[:,3].mean(),bas[:,3].std(),r[r[:,5]>-54.2][:,3].mean()))
