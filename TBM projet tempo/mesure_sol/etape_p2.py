import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from apparie import *; from recale import recale
W,H=1364,866
D=vue.Decor(); D.ajoute('TBM960_GROUPE_PARC',0,{'GPU_APPROCHE':0,'GPU_CABLE':99},sans=('CABLE_RANGE','CABLE_RANGE_MESH'))
J=vue.lit('essai_2312/p2_groupe.png'); Jg=gris(J)
mp=np.ones((H,W),bool); mp[210:248,768:1306]=False; mp[388:420,170:202]=False      # bandeau de l'infobulle, curseur
p=np.load('mesure_sol/p2_init.npy')
for tour,(R,h,s) in enumerate(((10,14,1.2),(6,12,.8),(4,12,.6),(3,12,.6))):
    t=time.time(); I,P,X,q,N=D.photo(p,W,H); m=(X[...,0]>=0)
    # on ignore les roues sous le sol : pixels de pneu sous la coupe, traites a part
    nm=D.noms(X); 
    A=flou(gris(I),s); B=flou(Jg,s*.6); r=apparie(A,B,m,h=h,R=R,pas=7,masque_photo=mp,seuil=.8)
    X3,uv,L=equations(r,P); ok=np.isfinite(X3).all(1); r,X3,uv,L=r[ok],X3[ok],uv[ok],L[ok]
    p,e,w,C,bon=recale(X3,uv,L,p,tukey=(4,2.5,1.5,1.2)[tour])
    print('tour',tour,'vignettes',len(r),'gardees',bon.sum(),'eqm %.3f px'%np.sqrt((e[bon]**2).mean()),'mediane %.3f'%np.median(e[bon]),np.round(p,4),'%.1fs'%(time.time()-t)); print('   sigma',np.round(np.sqrt(np.diag(C)),4))
np.save('mesure_sol/p2_cam1.npy',p); np.savez('mesure_sol/p2_vig1.npz',r=r,X=X3,uv=uv,L=L,w=w,e=e)
vue.sauve(I,'mesure_sol/crops/r2_1.png')
k1=np.r_[p,0.]; pk,e2,w2,C2,b2=recale(X3,uv,L,k1,tukey=1.2); print('avec distorsion k1',np.round(pk,4),'sigma k1',np.sqrt(C2[9,9]),'eqm %.3f'%np.sqrt((e2[b2]**2).mean()),b2.sum())
